"""FastAPI local server for Raff (رفّ المحفوظات)."""

from __future__ import annotations

from contextlib import asynccontextmanager
import json
from pathlib import Path
from typing import Any
import zipfile

from fastapi import Body, FastAPI, File, Form, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, PlainTextResponse, Response

from backend.categorizer import CATEGORY_ORDER, extract_entities_for_item
from backend.config import (
    FRONTEND_DIR,
    MEDIA_DIR,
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
    list_jobs,
    list_todos,
    remove_item_from_collection,
    update_entity,
    update_item,
    update_todo,
    upsert_entities,
)
from backend.exporters import export_json, export_markdown
from bridge.assistant import ask_about_item, ask_vault, list_ollama_models
from ingestion.router import ingest_bytes, ingest_urls_text
from pipeline.worker import pipeline_worker


@asynccontextmanager
async def lifespan(_app: FastAPI):
    ensure_dirs()
    init_db()
    pipeline_worker.start()
    try:
        yield
    finally:
        pipeline_worker.stop()


app = FastAPI(title="Raff — رفّ المحفوظات", version="2.2.0", lifespan=lifespan)


@app.get("/")
def serve_index():
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/styles.css")
def serve_css():
    return FileResponse(FRONTEND_DIR / "styles.css", media_type="text/css")


@app.get("/app.js")
def serve_js():
    return FileResponse(FRONTEND_DIR / "app.js", media_type="application/javascript")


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
        stats = get_stats(conn, platform=platform, collection_id=collection_id)
        stats["category_order"] = CATEGORY_ORDER
        return stats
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
def api_patch_item(item_id: int, payload: dict[str, Any] = Body(...)):
    conn = get_connection()
    try:
        item = update_item(conn, item_id, payload)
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
def api_ask_about_item(item_id: int, payload: dict[str, Any] = Body(...)):
    question = (payload.get("question") or "").strip()
    if not question:
        raise HTTPException(status_code=400, detail="question is required")
    agent = payload.get("agent")
    allow_actions = bool(payload.get("allow_actions", False))
    history = payload.get("history") if isinstance(payload.get("history"), list) else []
    lang = payload.get("lang") or "ar"
    conn = get_connection()
    try:
        return ask_about_item(
            conn,
            item_id,
            question,
            agent_override=agent,
            allow_actions=allow_actions,
            history=history,
            lang=lang,
        )
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))
    finally:
        conn.close()


@app.post("/api/items/bulk")
def api_bulk_action(payload: dict[str, Any] = Body(...)):
    item_ids = [int(x) for x in (payload.get("item_ids") or [])]
    action = payload.get("action")
    if not item_ids or not action:
        raise HTTPException(status_code=400, detail="item_ids and action are required")

    conn = get_connection()
    try:
        affected = 0
        if action in ("mark_watched", "mark_unwatched"):
            val = 1 if action == "mark_watched" else 0
            for iid in item_ids:
                if update_item(conn, iid, {"watched": val}):
                    affected += 1
        elif action == "queue_download":
            for iid in item_ids:
                enqueue_job(conn, iid, "transcribe_and_download")
                affected += 1
            pipeline_worker.wake()
        elif action == "add_to_collection":
            col_id = int(payload.get("collection_id") or 0)
            if not col_id:
                raise HTTPException(status_code=400, detail="collection_id required")
            affected = add_items_to_collection(conn, col_id, item_ids)
        elif action == "delete":
            for iid in item_ids:
                if delete_item(conn, iid):
                    affected += 1
        else:
            raise HTTPException(status_code=400, detail=f"Unknown bulk action: {action}")
        conn.commit()
        return {"ok": True, "action": action, "affected": affected}
    finally:
        conn.close()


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
def api_ingest_urls(payload: dict[str, Any] = Body(...)):
    text = (payload.get("text") or "").strip()
    platform = payload.get("platform") or "auto"
    if not text:
        raise HTTPException(status_code=400, detail="text is required")
    conn = get_connection()
    try:
        return ingest_urls_text(conn, text, platform_hint=platform)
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
def api_patch_entity(entity_id: int, payload: dict[str, Any] = Body(...)):
    conn = get_connection()
    try:
        ent = update_entity(conn, entity_id, payload)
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
def api_create_collection(payload: dict[str, Any] = Body(...)):
    name = (payload.get("name") or "").strip()
    if not name:
        raise HTTPException(status_code=400, detail="Collection name is required")
    conn = get_connection()
    try:
        col = create_collection(
            conn,
            name=name,
            description=payload.get("description") or "",
            color=payload.get("color") or "#C24E2A",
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
def api_add_collection_items(collection_id: int, payload: dict[str, Any] = Body(...)):
    item_ids = [int(x) for x in (payload.get("item_ids") or [])]
    conn = get_connection()
    try:
        added = add_items_to_collection(conn, collection_id, item_ids)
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
def api_create_todo(payload: dict[str, Any] = Body(...)):
    title = (payload.get("title") or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="Todo title is required")
    conn = get_connection()
    try:
        todo = create_todo(
            conn,
            title=title,
            bucket=payload.get("bucket") or "watch",
            item_id=payload.get("item_id"),
            entity_id=payload.get("entity_id"),
            url=payload.get("url") or "",
            ref_label=payload.get("ref_label") or "",
        )
        conn.commit()
        return todo
    finally:
        conn.close()


@app.patch("/api/todos/{todo_id}")
def api_patch_todo(todo_id: int, payload: dict[str, Any] = Body(...)):
    conn = get_connection()
    try:
        todo = update_todo(conn, todo_id, payload)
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


@app.get("/api/jobs")
def api_list_jobs():
    conn = get_connection()
    try:
        return {"jobs": list_jobs(conn)}
    finally:
        conn.close()


@app.post("/api/items/{item_id}/queue")
def api_queue_item(item_id: int, payload: dict[str, Any] = Body(default={})):
    action = payload.get("action") or "transcribe_and_download"
    conn = get_connection()
    try:
        if not get_item(conn, item_id):
            raise HTTPException(status_code=404, detail="Item not found")
        job = enqueue_job(conn, item_id, action=action)
        conn.commit()
        pipeline_worker.wake()
        return job
    finally:
        conn.close()


@app.post("/api/assistant/ask")
def api_assistant_ask(payload: dict[str, Any] = Body(...)):
    question = (payload.get("question") or "").strip()
    if not question:
        raise HTTPException(status_code=400, detail="question is required")
    mode = payload.get("mode")
    platform = payload.get("platform")
    lang = payload.get("lang") or "ar"
    conn = get_connection()
    try:
        return ask_vault(conn, question, mode_override=mode, platform=platform, lang=lang)
    finally:
        conn.close()


@app.get("/api/settings")
def api_get_settings():
    return {
        "settings": load_settings(),
        "available_clis": detect_available_clis(),
    }


@app.patch("/api/settings")
def api_patch_settings(payload: dict[str, Any] = Body(...)):
    updated = save_settings(payload)
    return {
        "settings": updated,
        "available_clis": detect_available_clis(),
    }


@app.get("/api/settings/ollama-models")
def api_ollama_models(url: str | None = Query(default=None)):
    return list_ollama_models(url)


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
