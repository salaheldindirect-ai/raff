"""FastAPI local server for Raff (رفّ المحفوظات)."""

from __future__ import annotations

from collections import deque
from contextlib import asynccontextmanager
import json
import threading
import time
from typing import Any
from urllib.parse import urlparse
import zipfile

from fastapi import Body, FastAPI, File, Form, HTTPException, Query, Request, UploadFile
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response

from backend.categorizer import extract_entities_for_item
from backend.config import (
    FRONTEND_DIR,
    MEDIA_DIR,
    ROOT_DIR,
    detect_available_clis,
    ensure_dirs,
    load_settings,
    save_settings,
)
from backend.database import (
    add_items_to_collection,
    build_watch_plan,
    create_collection,
    create_todo,
    delete_collection,
    delete_item,
    delete_todo,
    enqueue_job,
    get_connection,
    get_item,
    get_random_unwatched,
    get_stats,
    init_db,
    list_collections,
    list_entities,
    list_items,
    list_todos,
    remove_item_from_collection,
    update_entity,
    update_item,
    update_todo,
    upsert_entities,
)
from backend.exporters import export_json, export_markdown
from backend.schemas import (
    AssistantAskRequest,
    CollectionCreate,
    CollectionItemsAdd,
    EntityPatch,
    ItemAskRequest,
    ItemPatch,
    QueueItemRequest,
    SettingsPatch,
    TodoCreate,
    TodoPatch,
    UrlsIngestRequest,
)
from bridge.assistant import ask_about_item, ask_vault, list_ollama_models
from ingestion.router import ingest_bytes, ingest_urls_text
from pipeline.worker import media_deps_available, pipeline_worker

_ALLOWED_HOSTS = {"127.0.0.1", "localhost", "::1"}
_MUTATING_METHODS = {"POST", "PATCH", "PUT", "DELETE"}
_CSP_HEADER = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; media-src 'self'; font-src 'self'; connect-src 'self'; "
    "frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
)

_AI_RATE_LIMIT = 10
_AI_RATE_WINDOW_SEC = 60.0
_AI_REQ_TIMES: deque[float] = deque()
_AI_RATE_LOCK = threading.Lock()
_AI_SEMAPHORE = threading.BoundedSemaphore(2)


def _reset_ai_rate_limiter() -> None:
    """Reset the in-memory AI rate limiter (used by automated tests)."""
    with _AI_RATE_LOCK:
        _AI_REQ_TIMES.clear()


def _check_ai_rate_limit() -> None:
    now = time.monotonic()
    with _AI_RATE_LOCK:
        while _AI_REQ_TIMES and (now - _AI_REQ_TIMES[0]) > _AI_RATE_WINDOW_SEC:
            _AI_REQ_TIMES.popleft()
        if len(_AI_REQ_TIMES) >= _AI_RATE_LIMIT:
            raise HTTPException(
                status_code=429,
                detail="Too many AI requests. Please wait a minute before trying again.",
            )
        _AI_REQ_TIMES.append(now)


def _parse_host_header(host_header: str) -> tuple[str, int | None]:
    raw = (host_header or "").strip()
    if not raw:
        return "", None
    parsed = urlparse(f"//{raw}")
    try:
        port = parsed.port
    except ValueError:
        return "", None
    return (parsed.hostname or "").lower(), port


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_dirs()
    init_db()
    conn = get_connection()
    try:
        pending = conn.execute(
            "SELECT COUNT(*) FROM pipeline_jobs WHERE status IN ('queued', 'running')"
        ).fetchone()[0]
    finally:
        conn.close()
    if pending > 0:
        pipeline_worker.start()
    try:
        yield
    finally:
        pipeline_worker.stop()


app = FastAPI(title="Raff — رفّ المحفوظات", version="2.2.0", lifespan=lifespan)


@app.middleware("http")
async def security_guard_middleware(request: Request, call_next):
    host_name, host_port = _parse_host_header(request.headers.get("host", ""))
    if host_name not in _ALLOWED_HOSTS:
        return JSONResponse(status_code=403, content={"detail": "Forbidden Host header."})

    if request.method in _MUTATING_METHODS:
        sec_fetch = (request.headers.get("sec-fetch-site") or "").strip().lower()
        if sec_fetch and sec_fetch not in ("same-origin", "none"):
            return JSONResponse(status_code=403, content={"detail": "Cross-site request blocked."})

        origin = (request.headers.get("origin") or "").strip()
        if origin:
            op = urlparse(origin)
            try:
                o_port = op.port
            except ValueError:
                return JSONResponse(status_code=403, content={"detail": "Invalid Origin header."})
            o_host = (op.hostname or "").lower()
            default_h_port = 80 if op.scheme == "http" else (443 if op.scheme == "https" else None)
            effective_o_port = o_port if o_port is not None else default_h_port
            effective_h_port = host_port if host_port is not None else default_h_port
            if (
                op.scheme not in ("http", "https")
                or o_host not in _ALLOWED_HOSTS
                or effective_o_port != effective_h_port
            ):
                return JSONResponse(status_code=403, content={"detail": "Cross-origin request blocked."})

    response = await call_next(request)
    response.headers["Content-Security-Policy"] = _CSP_HEADER
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


@app.get("/")
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/styles.css")
def serve_css():
    return FileResponse(FRONTEND_DIR / "styles.css", media_type="text/css")


@app.get("/theme-init.js")
def serve_theme_init():
    return FileResponse(FRONTEND_DIR / "theme-init.js", media_type="application/javascript")


@app.get("/app.js")
def serve_js():
    return FileResponse(FRONTEND_DIR / "app.js", media_type="application/javascript")


@app.get("/storage-adapter.js")
def serve_storage_adapter():
    return FileResponse(FRONTEND_DIR / "storage-adapter.js", media_type="application/javascript")


@app.get("/manifest.webmanifest")
def serve_manifest():
    return FileResponse(FRONTEND_DIR / "manifest.webmanifest", media_type="application/manifest+json")


@app.get("/sw.js")
def serve_sw():
    return FileResponse(
        FRONTEND_DIR / "sw.js",
        media_type="application/javascript",
        headers={"Cache-Control": "no-cache"},
    )


@app.get("/icons/{filename}")
def serve_icon(filename: str):
    icons_dir = (FRONTEND_DIR / "icons").resolve()
    icon_file = (icons_dir / filename).resolve()
    if not icon_file.exists() or icon_file.parent != icons_dir:
        raise HTTPException(status_code=404, detail="Icon not found")
    suffix = icon_file.suffix.lower()
    if suffix == ".svg":
        return FileResponse(icon_file, media_type="image/svg+xml")
    if suffix == ".png":
        return FileResponse(icon_file, media_type="image/png")
    raise HTTPException(status_code=404, detail="Icon not found")


@app.get("/demo_export.json")
def serve_demo_export():
    demo_file = (ROOT_DIR / "sample_data" / "demo_export.json").resolve()
    if not demo_file.exists():
        raise HTTPException(status_code=404, detail="Demo export not found")
    return FileResponse(demo_file, media_type="application/json")


@app.get("/favicon.ico")
def serve_favicon():
    svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        '<rect width="32" height="32" rx="8" fill="#49301F"/>'
        '<path d="M9.5 6.5h13a1.5 1.5 0 0 1 1.5 1.5v17.5L16 20.5 8 25.5V8a1.5 1.5 0 0 1 1.5-1.5Z" '
        'fill="none" stroke="#F6F0E6" stroke-width="2" stroke-linejoin="round"/>'
        '<circle cx="16" cy="13" r="2.2" fill="#7CC4F8"/>'
        "</svg>"
    )
    return Response(content=svg, media_type="image/svg+xml")


@app.get("/fonts/{filename}")
def serve_font(filename: str):
    font_file = (FRONTEND_DIR / "fonts" / filename).resolve()
    if not font_file.exists() or font_file.parent != (FRONTEND_DIR / "fonts").resolve():
        raise HTTPException(status_code=404, detail="Font not found")
    return FileResponse(font_file, media_type="font/ttf")


@app.get("/media/{filename}")
def serve_media(filename: str):
    media_file = (MEDIA_DIR / filename).resolve()
    if not media_file.exists() or media_file.parent != MEDIA_DIR.resolve():
        raise HTTPException(status_code=404, detail="Media file not found")
    return FileResponse(media_file)


@app.get("/api/health")
def api_health():
    conn = get_connection()
    try:
        total = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]
    finally:
        conn.close()
    return {"status": "ok", "items_count": total, "clis": detect_available_clis()}


@app.get("/api/stats")
def api_stats(
    platform: str | None = Query(default=None),
    collection_id: int | None = Query(default=None),
):
    conn = get_connection()
    try:
        return get_stats(conn, platform=platform, collection_id=collection_id)
    finally:
        conn.close()


@app.get("/api/items")
def api_list_items(
    platform: str | None = Query(default=None),
    category: str | None = Query(default=None),
    watched: int | None = Query(default=None),
    favorite: int | None = Query(default=None),
    highlighted: int | None = Query(default=None),
    offline_only: bool = Query(default=False),
    collection_id: int | None = Query(default=None),
    q: str | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
):
    conn = get_connection()
    try:
        return list_items(
            conn,
            platform=platform,
            category=category,
            watched=watched,
            favorite=favorite,
            highlighted=highlighted,
            offline_only=offline_only,
            collection_id=collection_id,
            q=q,
            limit=limit,
            offset=offset,
        )
    finally:
        conn.close()


@app.get("/api/items/{item_id}")
def api_get_item(item_id: int):
    conn = get_connection()
    try:
        item = get_item(conn, item_id)
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        return item
    finally:
        conn.close()


@app.patch("/api/items/{item_id}")
def api_patch_item(item_id: int, payload: ItemPatch):
    conn = get_connection()
    try:
        item = update_item(conn, item_id, payload.model_dump(exclude_none=True))
        if not item:
            raise HTTPException(status_code=404, detail="Item not found")
        conn.commit()
        return item
    finally:
        conn.close()


@app.delete("/api/items/{item_id}")
def api_delete_item(item_id: int):
    conn = get_connection()
    try:
        ok = delete_item(conn, item_id)
        conn.commit()
        if not ok:
            raise HTTPException(status_code=404, detail="Item not found")
        return {"deleted": True, "id": item_id}
    finally:
        conn.close()


@app.post("/api/items/{item_id}/ask")
def api_ask_about_item(item_id: int, payload: ItemAskRequest):
    _check_ai_rate_limit()
    if not _AI_SEMAPHORE.acquire(blocking=False):
        raise HTTPException(
            status_code=429,
            detail="AI assistant is busy handling other requests. Please retry shortly.",
        )
    conn = get_connection()
    try:
        history = [{"role": t.role, "content": t.content} for t in payload.history]
        return ask_about_item(
            conn,
            item_id,
            payload.question,
            agent_override=payload.agent,
            history=history,
            lang=payload.lang,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    finally:
        conn.close()
        _AI_SEMAPHORE.release()


MAX_UPLOAD_BYTES = 100 * 1024 * 1024  # 100 MB safety guard


@app.post("/api/ingest/upload")
async def api_ingest_upload(
    file: UploadFile = File(...),
    platform: str = Form("auto"),
):
    raw = await file.read()
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="حجم الملف يتجاوز الحد الأقصى (100 ميجابايت) / File exceeds 100 MB limit.",
        )
    conn = get_connection()
    try:
        res = ingest_bytes(conn, file.filename or "upload.txt", raw, platform_hint=platform)
        return res
    except zipfile.BadZipFile:
        raise HTTPException(
            status_code=400,
            detail="ملف ZIP تالف أو غير صالح / Invalid or corrupted ZIP archive.",
        )
    except (json.JSONDecodeError, UnicodeDecodeError):
        raise HTTPException(
            status_code=400,
            detail="ملف JSON غير صالح أو تالف / Invalid or malformed JSON file.",
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        conn.close()


@app.post("/api/ingest/urls")
def api_ingest_urls(payload: UrlsIngestRequest):
    text = payload.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="text is required")
    conn = get_connection()
    try:
        return ingest_urls_text(conn, text, platform_hint=payload.platform)
    finally:
        conn.close()


@app.get("/api/entities")
def api_list_entities(
    entity_type: str | None = Query(default=None),
    completed: int | None = Query(default=None),
    platform: str | None = Query(default=None),
    collection_id: int | None = Query(default=None),
    q: str | None = Query(default=None),
):
    conn = get_connection()
    try:
        return {
            "entities": list_entities(
                conn,
                entity_type=entity_type,
                completed=completed,
                platform=platform,
                collection_id=collection_id,
                q=q,
            )
        }
    finally:
        conn.close()


@app.patch("/api/entities/{entity_id}")
def api_patch_entity(entity_id: int, payload: EntityPatch):
    conn = get_connection()
    try:
        ent = update_entity(conn, entity_id, payload.model_dump(exclude_none=True))
        conn.commit()
        if not ent:
            raise HTTPException(status_code=404, detail="Entity not found")
        return ent
    finally:
        conn.close()


@app.post("/api/entities/reextract")
def api_reextract_entities():
    conn = get_connection()
    try:
        rows = conn.execute("SELECT * FROM items").fetchall()
        added = 0
        for r in rows:
            ents = extract_entities_for_item(dict(r))
            if ents:
                added += upsert_entities(conn, r["id"], ents)
        conn.commit()
        return {"ok": True, "added": added}
    finally:
        conn.close()


@app.get("/api/planner")
def api_planner(
    minutes: int = Query(default=15, ge=5, le=240),
    category: str | None = Query(default=None),
    platform: str | None = Query(default=None),
    collection_id: int | None = Query(default=None),
    include_watched: bool = Query(default=False),
):
    conn = get_connection()
    try:
        return build_watch_plan(
            conn,
            minutes=minutes,
            category=category,
            platform=platform,
            collection_id=collection_id,
            include_watched=include_watched,
        )
    finally:
        conn.close()


@app.get("/api/surprise")
def api_surprise(
    platform: str | None = Query(default=None),
    category: str | None = Query(default=None),
    collection_id: int | None = Query(default=None),
):
    conn = get_connection()
    try:
        item = get_random_unwatched(
            conn, platform=platform, category=category, collection_id=collection_id
        )
        if not item:
            raise HTTPException(status_code=404, detail="No items in vault yet")
        return item
    finally:
        conn.close()


@app.get("/api/collections")
def api_list_collections(platform: str | None = Query(default=None)):
    conn = get_connection()
    try:
        return {"collections": list_collections(conn, platform=platform)}
    finally:
        conn.close()


@app.post("/api/collections")
def api_create_collection(payload: CollectionCreate):
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Collection name is required")
    conn = get_connection()
    try:
        col = create_collection(
            conn,
            name=name,
            description=payload.description,
            color=payload.color,
        )
        conn.commit()
        return col
    finally:
        conn.close()


@app.delete("/api/collections/{collection_id}")
def api_delete_collection(collection_id: int):
    conn = get_connection()
    try:
        ok = delete_collection(conn, collection_id)
        conn.commit()
        if not ok:
            raise HTTPException(status_code=404, detail="Collection not found")
        return {"deleted": True}
    finally:
        conn.close()


@app.post("/api/collections/{collection_id}/items")
def api_add_collection_items(collection_id: int, payload: CollectionItemsAdd):
    conn = get_connection()
    try:
        added = add_items_to_collection(conn, collection_id, payload.item_ids)
        conn.commit()
        return {"ok": True, "added": added}
    finally:
        conn.close()


@app.delete("/api/collections/{collection_id}/items/{item_id}")
def api_remove_collection_item(collection_id: int, item_id: int):
    conn = get_connection()
    try:
        ok = remove_item_from_collection(conn, collection_id, item_id)
        conn.commit()
        return {"ok": ok}
    finally:
        conn.close()


@app.get("/api/todos")
def api_list_todos(
    bucket: str | None = Query(default=None),
    done: int | None = Query(default=None),
):
    conn = get_connection()
    try:
        return {"todos": list_todos(conn, bucket=bucket, done=done)}
    finally:
        conn.close()


@app.post("/api/todos")
def api_create_todo(payload: TodoCreate):
    title = payload.title.strip()
    if not title:
        raise HTTPException(status_code=400, detail="Todo title is required")
    conn = get_connection()
    try:
        todo = create_todo(
            conn,
            title=title,
            bucket=payload.bucket,
            item_id=payload.item_id,
            entity_id=payload.entity_id,
            url=payload.url,
            ref_label=payload.ref_label,
        )
        conn.commit()
        return todo
    finally:
        conn.close()


@app.patch("/api/todos/{todo_id}")
def api_patch_todo(todo_id: int, payload: TodoPatch):
    conn = get_connection()
    try:
        todo = update_todo(conn, todo_id, payload.model_dump(exclude_none=True))
        conn.commit()
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        return todo
    finally:
        conn.close()


@app.delete("/api/todos/{todo_id}")
def api_delete_todo(todo_id: int):
    conn = get_connection()
    try:
        ok = delete_todo(conn, todo_id)
        conn.commit()
        if not ok:
            raise HTTPException(status_code=404, detail="Todo not found")
        return {"deleted": True}
    finally:
        conn.close()


@app.post("/api/items/{item_id}/queue")
def api_queue_item(item_id: int, payload: QueueItemRequest = Body(default=QueueItemRequest())):
    ok, err_hint = media_deps_available()
    if not ok:
        raise HTTPException(status_code=503, detail=err_hint)
    conn = get_connection()
    try:
        if not get_item(conn, item_id):
            raise HTTPException(status_code=404, detail="Item not found")
        job = enqueue_job(conn, item_id, action=payload.action)
        conn.commit()
        pipeline_worker.start()
        pipeline_worker.wake()
        return job
    finally:
        conn.close()


@app.post("/api/assistant/ask")
def api_assistant_ask(payload: AssistantAskRequest):
    _check_ai_rate_limit()
    if not _AI_SEMAPHORE.acquire(blocking=False):
        raise HTTPException(
            status_code=429,
            detail="AI assistant is busy handling other requests. Please retry shortly.",
        )
    conn = get_connection()
    try:
        return ask_vault(
            conn,
            payload.question,
            mode_override=payload.mode,
            platform=payload.platform,
            lang=payload.lang,
        )
    finally:
        conn.close()
        _AI_SEMAPHORE.release()


@app.get("/api/settings")
def api_get_settings():
    return {
        "settings": load_settings(),
        "available_clis": detect_available_clis(),
    }


@app.patch("/api/settings")
def api_patch_settings(payload: SettingsPatch):
    updated = save_settings(payload.model_dump(exclude_none=True))
    return {
        "settings": updated,
        "available_clis": detect_available_clis(),
    }


@app.get("/api/settings/ollama-models")
def api_ollama_models(url: str | None = Query(default=None)):
    try:
        return list_ollama_models(url)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))


@app.get("/api/export/markdown")
def api_export_markdown():
    conn = get_connection()
    try:
        md = export_markdown(conn)
        return Response(
            content=md.encode("utf-8"),
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="raff-backup.md"'},
        )
    finally:
        conn.close()


@app.get("/api/export/json")
def api_export_json():
    conn = get_connection()
    try:
        raw = export_json(conn)
        return PlainTextResponse(
            content=raw,
            media_type="application/json; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="raff-backup.json"'},
        )
    finally:
        conn.close()
