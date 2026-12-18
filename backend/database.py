"""SQLite + FTS5 database layer for Raff."""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from backend.config import DB_PATH, ensure_dirs

SCHEMA_SQL = """
PRAGMA journal_mode = WAL;
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    platform TEXT NOT NULL,
    item_type TEXT NOT NULL,
    url TEXT NOT NULL,
    canonical_url TEXT NOT NULL UNIQUE,
    shortcode TEXT DEFAULT '',
    title TEXT DEFAULT '',
    owner_name TEXT DEFAULT '',
    owner_username TEXT DEFAULT '',
    saved_at TEXT DEFAULT '',
    duration_seconds REAL,
    category TEXT DEFAULT 'غير مصنف',
    summary TEXT DEFAULT '',
    caption TEXT DEFAULT '',
    transcript TEXT DEFAULT '',
    transcript_language TEXT DEFAULT '',
    personal_notes TEXT DEFAULT '',
    local_media_path TEXT DEFAULT '',
    media_status TEXT DEFAULT 'none',
    status TEXT DEFAULT 'ok',
    watched INTEGER DEFAULT 0,
    favorite INTEGER DEFAULT 0,
    highlighted INTEGER DEFAULT 0,
    highlight_text TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE VIRTUAL TABLE IF NOT EXISTS items_fts USING fts5(
    title,
    owner_name,
    owner_username,
    category,
    summary,
    caption,
    transcript,
    personal_notes,
    content='items',
    content_rowid='id',
    tokenize='unicode61'
);

CREATE TRIGGER IF NOT EXISTS items_ai AFTER INSERT ON items BEGIN
    INSERT INTO items_fts(rowid, title, owner_name, owner_username, category, summary, caption, transcript, personal_notes)
    VALUES (new.id, new.title, new.owner_name, new.owner_username, new.category, new.summary, new.caption, new.transcript, new.personal_notes);
END;

CREATE TRIGGER IF NOT EXISTS items_ad AFTER DELETE ON items BEGIN
    INSERT INTO items_fts(items_fts, rowid, title, owner_name, owner_username, category, summary, caption, transcript, personal_notes)
    VALUES ('delete', old.id, old.title, old.owner_name, old.owner_username, old.category, old.summary, old.caption, old.transcript, old.personal_notes);
END;

CREATE TRIGGER IF NOT EXISTS items_au AFTER UPDATE ON items BEGIN
    INSERT INTO items_fts(items_fts, rowid, title, owner_name, owner_username, category, summary, caption, transcript, personal_notes)
    VALUES ('delete', old.id, old.title, old.owner_name, old.owner_username, old.category, old.summary, old.caption, old.transcript, old.personal_notes);
    INSERT INTO items_fts(rowid, title, owner_name, owner_username, category, summary, caption, transcript, personal_notes)
    VALUES (new.id, new.title, new.owner_name, new.owner_username, new.category, new.summary, new.caption, new.transcript, new.personal_notes);
END;

CREATE TABLE IF NOT EXISTS extracted_entities (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    entity_type TEXT NOT NULL,
    name TEXT NOT NULL,
    subtitle TEXT DEFAULT '',
    location_or_url TEXT DEFAULT '',
    maps_url TEXT DEFAULT '',
    completed INTEGER DEFAULT 0,
    notes TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    UNIQUE(item_id, entity_type, name)
);

CREATE TABLE IF NOT EXISTS collections (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    description TEXT DEFAULT '',
    color TEXT DEFAULT '#C24E2A',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS collection_items (
    collection_id INTEGER NOT NULL REFERENCES collections(id) ON DELETE CASCADE,
    item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    added_at TEXT NOT NULL,
    PRIMARY KEY(collection_id, item_id)
);

CREATE TABLE IF NOT EXISTS pipeline_jobs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL REFERENCES items(id) ON DELETE CASCADE,
    action TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'queued',
    error TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS todos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    bucket TEXT NOT NULL DEFAULT 'watch',
    item_id INTEGER REFERENCES items(id) ON DELETE SET NULL,
    entity_id INTEGER REFERENCES extracted_entities(id) ON DELETE SET NULL,
    url TEXT DEFAULT '',
    ref_label TEXT DEFAULT '',
    done INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_items_platform ON items(platform);
CREATE INDEX IF NOT EXISTS idx_items_category ON items(category);
CREATE INDEX IF NOT EXISTS idx_items_watched ON items(watched);
CREATE INDEX IF NOT EXISTS idx_entities_type ON extracted_entities(entity_type);
CREATE INDEX IF NOT EXISTS idx_jobs_status ON pipeline_jobs(status);
CREATE INDEX IF NOT EXISTS idx_todos_done ON todos(done);
CREATE INDEX IF NOT EXISTS idx_todos_bucket ON todos(bucket);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def get_connection(db_path: Path | None = None) -> sqlite3.Connection:
    ensure_dirs()
    path = db_path or DB_PATH
    conn = sqlite3.connect(str(path), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db(db_path: Path | None = None) -> None:
    conn = get_connection(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        # Safe idempotent migration for existing databases
        cols = {row["name"] for row in conn.execute("PRAGMA table_info(items)").fetchall()}
        if "highlighted" not in cols:
            conn.execute("ALTER TABLE items ADD COLUMN highlighted INTEGER DEFAULT 0")
        if "highlight_text" not in cols:
            conn.execute("ALTER TABLE items ADD COLUMN highlight_text TEXT DEFAULT ''")
        conn.commit()
    finally:
        conn.close()


def normalize_arabic_text(text: str) -> str:
    text = re.sub(r"[\u064B-\u065F\u0670]", "", text)
    text = text.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    text = text.replace("ى", "ي").replace("ة", "ه")
    return text.strip()


def _row_to_dict(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    return dict(row)


def upsert_item(conn: sqlite3.Connection, data: dict[str, Any]) -> tuple[int, str]:
    """Insert or enrich an existing item by canonical_url. Returns (item_id, 'inserted'|'updated'|'skipped')."""
    now = utc_now()
    canonical = data["canonical_url"]
    existing = conn.execute(
        "SELECT * FROM items WHERE canonical_url = ?", (canonical,)
    ).fetchone()

    if existing is None:
        cur = conn.execute(
            """
            INSERT INTO items (
                platform, item_type, url, canonical_url, shortcode, title,
                owner_name, owner_username, saved_at, duration_seconds,
                category, summary, caption, transcript, transcript_language,
                personal_notes, local_media_path, media_status, status,
                watched, favorite, created_at, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.get("platform", "web"),
                data.get("item_type", "Link"),
                data.get("url", canonical),
                canonical,
                data.get("shortcode", ""),
                data.get("title", ""),
                data.get("owner_name", ""),
                data.get("owner_username", ""),
                data.get("saved_at", ""),
                data.get("duration_seconds"),
                data.get("category", "غير مصنف"),
                data.get("summary", ""),
                data.get("caption", ""),
                data.get("transcript", ""),
                data.get("transcript_language", ""),
                data.get("personal_notes", ""),
                data.get("local_media_path", ""),
                data.get("media_status", "none"),
                data.get("status", "ok"),
                int(bool(data.get("watched", 0))),
                int(bool(data.get("favorite", 0))),
                now,
                now,
            ),
        )
        return int(cur.lastrowid), "inserted"

    # Enrich empty/missing fields on existing record without clobbering user notes/flags
    updates: dict[str, Any] = {}
    enrich_fields = [
        "title",
        "owner_name",
        "owner_username",
        "saved_at",
        "duration_seconds",
        "summary",
        "caption",
        "transcript",
        "transcript_language",
        "local_media_path",
    ]
    for field in enrich_fields:
        new_val = data.get(field)
        old_val = existing[field]
        if new_val and (not old_val or (isinstance(new_val, str) and len(new_val) > len(str(old_val)) and field in ("caption", "transcript", "summary"))):
            updates[field] = new_val

    if data.get("category") and data["category"] != "غير مصنف" and existing["category"] in ("", "غير مصنف", None):
        updates["category"] = data["category"]

    if data.get("status") and existing["status"] in ("", "error", None) and data["status"] != "error":
        updates["status"] = data["status"]

    if not updates:
        return int(existing["id"]), "skipped"

    updates["updated_at"] = now
    set_clause = ", ".join(f"{k} = ?" for k in updates.keys())
    conn.execute(
        f"UPDATE items SET {set_clause} WHERE id = ?",
        (*updates.values(), existing["id"]),
    )
    return int(existing["id"]), "updated"


def _attach_item_relations(conn: sqlite3.Connection, items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not items:
        return items
    ids = [it["id"] for it in items]
    placeholders = ",".join("?" for _ in ids)

    ent_rows = conn.execute(
        f"SELECT * FROM extracted_entities WHERE item_id IN ({placeholders}) ORDER BY id",
        ids,
    ).fetchall()
    ent_map: dict[int, list[dict[str, Any]]] = {}
    for er in ent_rows:
        ent_map.setdefault(er["item_id"], []).append(dict(er))

    col_rows = conn.execute(
        f"""
        SELECT ci.item_id, c.id AS collection_id, c.name, c.color
        FROM collection_items ci
        JOIN collections c ON c.id = ci.collection_id
        WHERE ci.item_id IN ({placeholders})
        ORDER BY c.name
        """,
        ids,
    ).fetchall()
    col_map: dict[int, list[dict[str, Any]]] = {}
    for cr in col_rows:
        col_map.setdefault(cr["item_id"], []).append(
            {"id": cr["collection_id"], "name": cr["name"], "color": cr["color"]}
        )

    for it in items:
        it["entities"] = ent_map.get(it["id"], [])
        it["collections"] = col_map.get(it["id"], [])
    return items


def list_items(
    conn: sqlite3.Connection,
    *,
    platform: str | None = None,
    category: str | None = None,
    watched: int | None = None,
    favorite: int | None = None,
    highlighted: int | None = None,
    offline_only: bool = False,
    collection_id: int | None = None,
    q: str | None = None,
    limit: int = 200,
    offset: int = 0,
) -> dict[str, Any]:
    if q and q.strip():
        from backend.search_engine import deep_search

        res = deep_search(
            conn,
            q.strip(),
            platform=platform,
            category=category,
            watched=watched,
            favorite=favorite,
            highlighted=highlighted,
            offline_only=offline_only,
            collection_id=collection_id,
            limit=limit,
        )
        return {"total": res.get("total_matched", len(res["items"])), "items": res["items"]}

    where: list[str] = []
    params: list[Any] = []
    joins = ""

    if platform and platform != "all":
        where.append("i.platform = ?")
        params.append(platform)
    if category and category != "all":
        where.append("i.category = ?")
        params.append(category)
    if watched is not None:
        where.append("i.watched = ?")
        params.append(int(watched))
    if favorite is not None:
        where.append("i.favorite = ?")
        params.append(int(favorite))
    if highlighted is not None:
        where.append("i.highlighted = ?")
        params.append(int(highlighted))
    if offline_only:
        where.append("i.local_media_path != ''")
    if collection_id is not None:
        joins = "JOIN collection_items ci ON ci.item_id = i.id"
        where.append("ci.collection_id = ?")
        params.append(collection_id)

    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    total = conn.execute(
        f"SELECT COUNT(*) AS cnt FROM items i {joins} {where_sql}", params
    ).fetchone()["cnt"]

    rows = conn.execute(
        f"""
        SELECT i.* FROM items i
        {joins}
        {where_sql}
        ORDER BY i.id ASC
        LIMIT ? OFFSET ?
        """,
        (*params, limit, offset),
    ).fetchall()
    items = _attach_item_relations(conn, [dict(r) for r in rows])
    return {"total": int(total), "items": items}


def search_items_fts(
    conn: sqlite3.Connection,
    query: str,
    *,
    platform: str | None = None,
    category: str | None = None,
    watched: int | None = None,
    favorite: int | None = None,
    highlighted: int | None = None,
    offline_only: bool = False,
    collection_id: int | None = None,
    limit: int = 40,
) -> list[dict[str, Any]]:
    tokens = [t for t in re.split(r"\s+", query.strip()) if len(t) >= 1]
    extra_where: list[str] = []
    extra_params: list[Any] = []
    joins = ""

    if platform and platform != "all":
        extra_where.append("i.platform = ?")
        extra_params.append(platform)
    if category and category != "all":
        extra_where.append("i.category = ?")
        extra_params.append(category)
    if watched is not None:
        extra_where.append("i.watched = ?")
        extra_params.append(int(watched))
    if favorite is not None:
        extra_where.append("i.favorite = ?")
        extra_params.append(int(favorite))
    if offline_only:
        extra_where.append("i.local_media_path != ''")
    if collection_id is not None:
        joins = "JOIN collection_items ci ON ci.item_id = i.id"
        extra_where.append("ci.collection_id = ?")
        extra_params.append(collection_id)

    extra_sql = (" AND " + " AND ".join(extra_where)) if extra_where else ""

    rows: list[sqlite3.Row] = []
    if tokens:
        safe_tokens = [re.sub(r'["\'()*:]', "", t) for t in tokens]
        safe_tokens = [t for t in safe_tokens if t]
        if safe_tokens:
            fts_expr = " OR ".join(f'"{t}"*' for t in safe_tokens)
            try:
                rows = conn.execute(
                    f"""
                    SELECT i.*, bm25(items_fts) AS rank
                    FROM items_fts
                    JOIN items i ON i.id = items_fts.rowid
                    {joins}
                    WHERE items_fts MATCH ? {extra_sql}
                    ORDER BY rank ASC
                    LIMIT ?
                    """,
                    (fts_expr, *extra_params, limit),
                ).fetchall()
            except sqlite3.OperationalError:
                rows = []

    if not rows:
        # Fallback to normalized LIKE search across Arabic & English fields
        norm_q = normalize_arabic_text(query).lower()
        like_pat = f"%{query.strip()}%"
        all_rows = conn.execute(
            f"""
            SELECT i.* FROM items i
            {joins}
            WHERE 1=1 {extra_sql}
            ORDER BY i.id ASC
            """,
            extra_params,
        ).fetchall()
        matched_rows: list[sqlite3.Row] = []
        for r in all_rows:
            blob = " ".join(
                str(r[f] or "")
                for f in (
                    "title",
                    "owner_name",
                    "owner_username",
                    "category",
                    "summary",
                    "caption",
                    "transcript",
                    "personal_notes",
                )
            )
            if query.lower() in blob.lower() or norm_q in normalize_arabic_text(blob).lower():
                matched_rows.append(r)
            elif like_pat.strip("%") and like_pat.strip("%").lower() in blob.lower():
                matched_rows.append(r)
            if len(matched_rows) >= limit:
                break
        rows = matched_rows

    return _attach_item_relations(conn, [dict(r) for r in rows])


def get_item(conn: sqlite3.Connection, item_id: int) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if not row:
        return None
    return _attach_item_relations(conn, [dict(row)])[0]


def update_item(conn: sqlite3.Connection, item_id: int, updates: dict[str, Any]) -> dict[str, Any] | None:
    allowed = {
        "title",
        "category",
        "summary",
        "personal_notes",
        "watched",
        "favorite",
        "highlighted",
        "highlight_text",
        "local_media_path",
        "media_status",
        "transcript",
        "caption",
        "status",
    }
    clean = {k: v for k, v in updates.items() if k in allowed}
    if not clean:
        return get_item(conn, item_id)
    if "watched" in clean:
        clean["watched"] = int(bool(clean["watched"]))
    if "favorite" in clean:
        clean["favorite"] = int(bool(clean["favorite"]))
    if "highlighted" in clean:
        clean["highlighted"] = int(bool(clean["highlighted"]))
    clean["updated_at"] = utc_now()
    set_sql = ", ".join(f"{k} = ?" for k in clean.keys())
    conn.execute(f"UPDATE items SET {set_sql} WHERE id = ?", (*clean.values(), item_id))
    return get_item(conn, item_id)


def delete_item(conn: sqlite3.Connection, item_id: int) -> bool:
    cur = conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    return cur.rowcount > 0


def upsert_entities(
    conn: sqlite3.Connection, item_id: int, entities: list[dict[str, Any]]
) -> int:
    now = utc_now()
    inserted = 0
    for ent in entities:
        cur = conn.execute(
            """
            INSERT OR IGNORE INTO extracted_entities
                (item_id, entity_type, name, subtitle, location_or_url, maps_url, completed, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, 0, '', ?)
            """,
            (
                item_id,
                ent["entity_type"],
                ent["name"],
                ent.get("subtitle", ""),
                ent.get("location_or_url", ""),
                ent.get("maps_url", ""),
                now,
            ),
        )
        if cur.rowcount > 0:
            inserted += 1
    return inserted


def list_entities(
    conn: sqlite3.Connection,
    *,
    entity_type: str | None = None,
    completed: int | None = None,
    platform: str | None = None,
    collection_id: int | None = None,
    q: str | None = None,
) -> list[dict[str, Any]]:
    where: list[str] = []
    params: list[Any] = []
    joins = ""
    if platform and platform != "all":
        where.append("i.platform = ?")
        params.append(platform)
    if collection_id is not None:
        joins = "JOIN collection_items ci ON ci.item_id = i.id"
        where.append("ci.collection_id = ?")
        params.append(collection_id)
    if entity_type and entity_type != "all":
        where.append("e.entity_type = ?")
        params.append(entity_type)
    if completed is not None:
        where.append("e.completed = ?")
        params.append(int(completed))

    where_sql = f"WHERE {' AND '.join(where)}" if where else ""
    rows = conn.execute(
        f"""
        SELECT e.*, i.url AS source_url, i.platform AS source_platform,
               i.owner_name AS source_owner, i.owner_username AS source_username,
               i.summary AS source_summary
        FROM extracted_entities e
        JOIN items i ON i.id = e.item_id
        {joins}
        {where_sql}
        ORDER BY e.completed ASC, e.id ASC
        """,
        params,
    ).fetchall()
    results = [dict(r) for r in rows]
    if q and q.strip():
        from backend.search_engine import extract_query_terms, normalize_text

        _, concepts = extract_query_terms(q)
        if concepts:
            filtered: list[dict[str, Any]] = []
            for ent in results:
                blob = normalize_text(
                    f"{ent['name']} {ent['subtitle']} {ent['location_or_url']} {ent['source_owner']} {ent['source_summary']}"
                )
                if any(any(t in blob for t in grp) for grp in concepts):
                    filtered.append(ent)
            return filtered
    return results


def update_entity(
    conn: sqlite3.Connection, entity_id: int, updates: dict[str, Any]
) -> dict[str, Any] | None:
    allowed = {"completed", "notes"}
    clean = {k: v for k, v in updates.items() if k in allowed}
    if "completed" in clean:
        clean["completed"] = int(bool(clean["completed"]))
    if clean:
        set_sql = ", ".join(f"{k} = ?" for k in clean.keys())
        conn.execute(
            f"UPDATE extracted_entities SET {set_sql} WHERE id = ?",
            (*clean.values(), entity_id),
        )
    row = conn.execute(
        """
        SELECT e.*, i.url AS source_url, i.platform AS source_platform,
               i.owner_name AS source_owner, i.owner_username AS source_username,
               i.summary AS source_summary
        FROM extracted_entities e
        JOIN items i ON i.id = e.item_id
        WHERE e.id = ?
        """,
        (entity_id,),
    ).fetchone()
    return _row_to_dict(row)


def list_collections(conn: sqlite3.Connection, *, platform: str | None = None) -> list[dict[str, Any]]:
    if platform and platform != "all":
        rows = conn.execute(
            """
            SELECT c.*,
                   COUNT(CASE WHEN i.platform = ? THEN 1 END) AS item_count,
                   COUNT(ci.item_id) AS total_item_count
            FROM collections c
            LEFT JOIN collection_items ci ON ci.collection_id = c.id
            LEFT JOIN items i ON i.id = ci.item_id
            GROUP BY c.id
            ORDER BY c.id ASC
            """,
            (platform,),
        ).fetchall()
    else:
        rows = conn.execute(
            """
            SELECT c.*, COUNT(ci.item_id) AS item_count, COUNT(ci.item_id) AS total_item_count
            FROM collections c
            LEFT JOIN collection_items ci ON ci.collection_id = c.id
            GROUP BY c.id
            ORDER BY c.id ASC
            """
        ).fetchall()
    return [dict(r) for r in rows]


def create_collection(
    conn: sqlite3.Connection, name: str, description: str = "", color: str = "#C24E2A"
) -> dict[str, Any]:
    now = utc_now()
    conn.execute(
        "INSERT OR IGNORE INTO collections (name, description, color, created_at) VALUES (?, ?, ?, ?)",
        (name.strip(), description.strip(), color, now),
    )
    row = conn.execute(
        """
        SELECT c.*, COUNT(ci.item_id) AS item_count
        FROM collections c
        LEFT JOIN collection_items ci ON ci.collection_id = c.id
        WHERE c.name = ?
        GROUP BY c.id
        """,
        (name.strip(),),
    ).fetchone()
    return dict(row)


def delete_collection(conn: sqlite3.Connection, collection_id: int) -> bool:
    cur = conn.execute("DELETE FROM collections WHERE id = ?", (collection_id,))
    return cur.rowcount > 0


def add_items_to_collection(
    conn: sqlite3.Connection, collection_id: int, item_ids: list[int]
) -> int:
    now = utc_now()
    added = 0
    for iid in item_ids:
        cur = conn.execute(
            "INSERT OR IGNORE INTO collection_items (collection_id, item_id, added_at) VALUES (?, ?, ?)",
            (collection_id, iid, now),
        )
        if cur.rowcount > 0:
            added += 1
    return added


def remove_item_from_collection(
    conn: sqlite3.Connection, collection_id: int, item_id: int
) -> bool:
    cur = conn.execute(
        "DELETE FROM collection_items WHERE collection_id = ? AND item_id = ?",
        (collection_id, item_id),
    )
    return cur.rowcount > 0


def enqueue_job(
    conn: sqlite3.Connection, item_id: int, action: str = "transcribe_and_download"
) -> dict[str, Any]:
    now = utc_now()
    existing = conn.execute(
        "SELECT * FROM pipeline_jobs WHERE item_id = ? AND status IN ('queued', 'running')",
        (item_id,),
    ).fetchone()
    if existing:
        return dict(existing)
    cur = conn.execute(
        """
        INSERT INTO pipeline_jobs (item_id, action, status, error, created_at, updated_at)
        VALUES (?, ?, 'queued', '', ?, ?)
        """,
        (item_id, action, now, now),
    )
    conn.execute(
        "UPDATE items SET media_status = 'queued', updated_at = ? WHERE id = ?",
        (now, item_id),
    )
    row = conn.execute(
        "SELECT * FROM pipeline_jobs WHERE id = ?", (cur.lastrowid,)
    ).fetchone()
    return dict(row)


def list_jobs(conn: sqlite3.Connection, limit: int = 50) -> list[dict[str, Any]]:
    rows = conn.execute(
        """
        SELECT j.*, i.title, i.owner_username, i.url
        FROM pipeline_jobs j
        JOIN items i ON i.id = j.item_id
        ORDER BY j.id DESC
        LIMIT ?
        """,
        (limit,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_stats(
    conn: sqlite3.Connection,
    *,
    platform: str | None = None,
    collection_id: int | None = None,
) -> dict[str, Any]:
    active_platform = platform if (platform and platform != "all") else "all"
    base_joins = "JOIN collection_items ci ON ci.item_id = i.id" if collection_id is not None else ""
    base_where: list[str] = []
    base_params: list[Any] = []
    if active_platform != "all":
        base_where.append("i.platform = ?")
        base_params.append(active_platform)
    if collection_id is not None:
        base_where.append("ci.collection_id = ?")
        base_params.append(collection_id)

    def _item_count(extra_cond: str = "") -> int:
        conds = list(base_where)
        if extra_cond:
            conds.append(extra_cond)
        w = f"WHERE {' AND '.join(conds)}" if conds else ""
        return conn.execute(f"SELECT COUNT(*) FROM items i {base_joins} {w}", base_params).fetchone()[0]

    total = _item_count()
    watched = _item_count("i.watched = 1")
    watchable_unwatched = _item_count("i.watched = 0 AND i.status != 'unavailable' AND i.platform != 'music'")
    favorites = _item_count("i.favorite = 1")
    offline = _item_count("i.local_media_path != ''")
    transcribed = _item_count("i.transcript != ''")
    highlighted_count = _item_count("i.highlighted = 1")

    # Global platform counts stay visible in the Archive Box switcher
    platform_rows = conn.execute(
        "SELECT platform, COUNT(*) AS cnt FROM items GROUP BY platform"
    ).fetchall()
    platforms = {r["platform"]: r["cnt"] for r in platform_rows}
    global_total = sum(platforms.values())

    cat_where = f"WHERE {' AND '.join(base_where)}" if base_where else ""
    category_rows = conn.execute(
        f"SELECT i.category, COUNT(*) AS cnt FROM items i {base_joins} {cat_where} GROUP BY i.category ORDER BY cnt DESC",
        base_params,
    ).fetchall()
    categories = [{"category": r["category"], "count": r["cnt"]} for r in category_rows]

    def _ent_count(ent_type: str, completed_only: bool = False) -> int:
        conds = ["e.entity_type = ?"] + list(base_where)
        params: list[Any] = [ent_type] + list(base_params)
        if completed_only:
            conds.append("e.completed = 1")
        return conn.execute(
            f"SELECT COUNT(*) FROM extracted_entities e JOIN items i ON i.id = e.item_id {base_joins} WHERE {' AND '.join(conds)}",
            params,
        ).fetchone()[0]

    places_total = _ent_count("place")
    places_done = _ent_count("place", completed_only=True)
    tools_total = _ent_count("tool")
    tools_done = _ent_count("tool", completed_only=True)

    todos_total = conn.execute("SELECT COUNT(*) FROM todos").fetchone()[0]
    todos_open = conn.execute("SELECT COUNT(*) FROM todos WHERE done = 0").fetchone()[0]

    return {
        "active_platform": active_platform,
        "collection_id": collection_id,
        "global_total": global_total,
        "total_items": total,
        "watched_count": watched,
        "unwatched_count": total - watched,
        "watchable_unwatched_count": watchable_unwatched,
        "favorites_count": favorites,
        "highlighted_count": highlighted_count,
        "offline_count": offline,
        "transcribed_count": transcribed,
        "platforms": platforms,
        "categories": categories,
        "places_total": places_total,
        "places_visited": places_done,
        "tools_total": tools_total,
        "tools_tried": tools_done,
        "todos_total": todos_total,
        "todos_open": todos_open,
    }


def list_todos(
    conn: sqlite3.Connection,
    *,
    bucket: str | None = None,
    done: int | None = None,
) -> list[dict[str, Any]]:
    where: list[str] = []
    params: list[Any] = []
    if bucket and bucket != "all":
        where.append("bucket = ?")
        params.append(bucket)
    if done is not None:
        where.append("done = ?")
        params.append(int(done))
    w_sql = f"WHERE {' AND '.join(where)}" if where else ""
    rows = conn.execute(
        f"SELECT * FROM todos {w_sql} ORDER BY done ASC, id DESC",
        params,
    ).fetchall()
    return [dict(r) for r in rows]


def create_todo(
    conn: sqlite3.Connection,
    *,
    title: str,
    bucket: str = "watch",
    item_id: int | None = None,
    entity_id: int | None = None,
    url: str = "",
    ref_label: str = "",
) -> dict[str, Any]:
    now = utc_now()
    clean_bucket = bucket if bucket in ("places", "tools", "watch") else "watch"
    cur = conn.execute(
        """
        INSERT INTO todos (title, bucket, item_id, entity_id, url, ref_label, done, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, 0, ?, ?)
        """,
        (title.strip(), clean_bucket, item_id, entity_id, url or "", ref_label or "", now, now),
    )
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (cur.lastrowid,)).fetchone()
    return dict(row)


def update_todo(conn: sqlite3.Connection, todo_id: int, updates: dict[str, Any]) -> dict[str, Any] | None:
    allowed = {"title", "bucket", "done", "ref_label", "url"}
    clean = {k: v for k, v in updates.items() if k in allowed}
    if not clean:
        row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
        return dict(row) if row else None
    if "done" in clean:
        clean["done"] = int(bool(clean["done"]))
    if "bucket" in clean and clean["bucket"] not in ("places", "tools", "watch"):
        clean["bucket"] = "watch"
    clean["updated_at"] = utc_now()
    set_sql = ", ".join(f"{k} = ?" for k in clean.keys())
    conn.execute(f"UPDATE todos SET {set_sql} WHERE id = ?", (*clean.values(), todo_id))
    row = conn.execute("SELECT * FROM todos WHERE id = ?", (todo_id,)).fetchone()
    return dict(row) if row else None


def delete_todo(conn: sqlite3.Connection, todo_id: int) -> bool:
    cur = conn.execute("DELETE FROM todos WHERE id = ?", (todo_id,))
    return cur.rowcount > 0


def build_watch_plan(
    conn: sqlite3.Connection,
    *,
    minutes: int = 15,
    category: str | None = None,
    platform: str | None = None,
    collection_id: int | None = None,
    include_watched: bool = False,
) -> dict[str, Any]:
    where = ["i.status != 'unavailable'", "i.platform != 'music'"]
    params: list[Any] = []
    joins = ""
    if not include_watched:
        where.append("i.watched = 0")
    if category and category != "all":
        where.append("i.category = ?")
        params.append(category)
    if platform and platform != "all":
        where.append("i.platform = ?")
        params.append(platform)
    if collection_id is not None:
        joins = "JOIN collection_items ci ON ci.item_id = i.id"
        where.append("ci.collection_id = ?")
        params.append(collection_id)

    rows = conn.execute(
        f"""
        SELECT i.* FROM items i
        {joins}
        WHERE {' AND '.join(where)}
        ORDER BY i.favorite DESC, COALESCE(i.duration_seconds, 45) ASC, i.id ASC
        """,
        params,
    ).fetchall()

    budget_seconds = max(60, int(minutes) * 60)
    selected: list[dict[str, Any]] = []
    used_seconds = 0.0

    for r in rows:
        item = dict(r)
        dur = float(item["duration_seconds"] or 45.0)
        if selected and used_seconds + dur > budget_seconds:
            continue
        selected.append(item)
        used_seconds += dur
        if used_seconds >= budget_seconds * 0.92 or len(selected) >= 20:
            break

    return {
        "target_minutes": minutes,
        "estimated_minutes": round(used_seconds / 60.0, 1),
        "count": len(selected),
        "items": _attach_item_relations(conn, selected),
    }


def get_random_unwatched(
    conn: sqlite3.Connection,
    *,
    platform: str | None = None,
    category: str | None = None,
    collection_id: int | None = None,
) -> dict[str, Any] | None:
    joins = "JOIN collection_items ci ON ci.item_id = i.id" if collection_id is not None else ""
    where = ["i.watched = 0", "i.status != 'unavailable'"]
    if platform != "music":
        where.append("i.platform != 'music'")
    params: list[Any] = []
    if platform and platform != "all":
        where.append("i.platform = ?")
        params.append(platform)
    if category and category != "all":
        where.append("i.category = ?")
        params.append(category)
    if collection_id is not None:
        where.append("ci.collection_id = ?")
        params.append(collection_id)

    row = conn.execute(
        f"SELECT i.* FROM items i {joins} WHERE {' AND '.join(where)} ORDER BY RANDOM() LIMIT 1",
        params,
    ).fetchone()
    if not row:
        fb_where = ["i.status != 'unavailable'"]
        fb_params: list[Any] = []
        if platform and platform != "all":
            fb_where.append("i.platform = ?")
            fb_params.append(platform)
        if collection_id is not None:
            fb_where.append("ci.collection_id = ?")
            fb_params.append(collection_id)
        row = conn.execute(
            f"SELECT i.* FROM items i {joins} WHERE {' AND '.join(fb_where)} ORDER BY RANDOM() LIMIT 1",
            fb_params,
        ).fetchone()
    if not row:
        return None
    return _attach_item_relations(conn, [dict(row)])[0]
