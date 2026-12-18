"""Markdown (Obsidian/Notion) and JSON exporters for Raff."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

from backend.categorizer import CATEGORY_ORDER
from backend.config import load_settings
from backend.database import get_stats, list_collections, list_entities, list_todos


def export_markdown(conn: sqlite3.Connection) -> str:
    stats = get_stats(conn)
    rows = [
        dict(r)
        for r in conn.execute("SELECT * FROM items ORDER BY id ASC").fetchall()
    ]
    places = list_entities(conn, entity_type="place")
    tools = list_entities(conn, entity_type="tool")
    collections = list_collections(conn)
    todos = list_todos(conn)

    grouped: dict[str, list[dict[str, Any]]] = {}
    for it in rows:
        grouped.setdefault(it["category"] or "غير مصنف", []).append(it)

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines: list[str] = [
        "---",
        f'exported_at: "{now}"',
        f"total_items: {stats['total_items']}",
        f"watched: {stats['watched_count']}",
        f"offline_media: {stats['offline_count']}",
        "---",
        "",
        "# رفّ المحفوظات — Raff Backup",
        "",
        f"- **إجمالي المحفوظات:** {stats['total_items']} (تمت المشاهدة: {stats['watched_count']} | مقتطفات مثبّتة: {stats.get('highlighted_count', 0)} | محفوظ أوفلاين: {stats['offline_count']})",
        f"- **قائمة التودو:** {stats.get('todos_total', 0)} (المفتوحة: {stats.get('todos_open', 0)})",
        f"- **الأماكن المستخرجة:** {stats['places_total']} (تمت الزيارة: {stats['places_visited']})",
        f"- **الأدوات والمشاريع المستخرجة:** {stats['tools_total']} (تمت التجربة: {stats['tools_tried']})",
        "",
    ]

    if todos:
        lines.append(f"## قائمة التودو ({len(todos)})")
        lines.append("")
        for td in todos:
            chk = "x" if td["done"] else " "
            ref = f" (`{td['ref_label']}`)" if td.get("ref_label") else ""
            link = f" — {td['url']}" if td.get("url") else ""
            lines.append(f"- [{chk}] [{td['bucket']}] **{td['title']}**{ref}{link}")
        lines.append("")

    if collections:
        lines.append("## المجموعات الخاصة")
        for c in collections:
            lines.append(f"- **{c['name']}** ({c['item_count']} عنصر) — {c['description']}")
        lines.append("")

    ordered_cats = list(CATEGORY_ORDER) + [
        c for c in grouped.keys() if c not in CATEGORY_ORDER
    ]
    for cat in ordered_cats:
        cat_items = grouped.get(cat, [])
        if not cat_items:
            continue
        lines.append(f"## {cat} ({len(cat_items)})")
        lines.append("")
        for it in cat_items:
            chk = "x" if it["watched"] else " "
            fav = " ★" if it["favorite"] else ""
            owner = it["owner_name"] or (f"@{it['owner_username']}" if it["owner_username"] else it["platform"])
            summary = it["summary"] or it["title"] or it["caption"][:140] or "بدون ملخص"
            lines.append(
                f"- [{chk}]{fav} **[{owner}]({it['url']})** (`{it['platform']}` · `{it['item_type']}` · `{it['saved_at']}`): {summary}"
            )
            if it.get("highlighted"):
                quote = it.get("highlight_text") or it.get("transcript") or ""
                if quote:
                    lines.append(f"  - ★ مقتطف مثبّت: «{quote[:220]}»")
            if it["personal_notes"]:
                lines.append(f"  - ملاحظتي: {it['personal_notes']}")
            if it["local_media_path"]:
                lines.append(f"  - ملف أوفلاين: `{it['local_media_path']}`")
        lines.append("")

    if places:
        lines.append(f"## الأماكن والمطاعم المستخرجة ({len(places)})")
        lines.append("")
        for p in places:
            chk = "x" if p["completed"] else " "
            lines.append(
                f"- [{chk}] **{p['name']}** — {p['subtitle']} | [خرائط جوجل]({p['maps_url']}) | [المصدر]({p['source_url']})"
            )
        lines.append("")

    if tools:
        lines.append(f"## الأدوات والمشاريع التقنية المستخرجة ({len(tools)})")
        lines.append("")
        for t in tools:
            chk = "x" if t["completed"] else " "
            link = f" | [الرابط]({t['location_or_url']})" if t["location_or_url"] else ""
            lines.append(
                f"- [{chk}] **{t['name']}** — {t['subtitle']}{link} | [الفيديو]({t['source_url']})"
            )
        lines.append("")

    return "\n".join(lines)


def export_json(conn: sqlite3.Connection) -> str:
    payload = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "stats": get_stats(conn),
        "settings": load_settings(),
        "collections": list_collections(conn),
        "todos": list_todos(conn),
        "items": [dict(r) for r in conn.execute("SELECT * FROM items ORDER BY id ASC").fetchall()],
        "extracted_entities": [
            dict(r) for r in conn.execute("SELECT * FROM extracted_entities ORDER BY id ASC").fetchall()
        ],
        "collection_items": [
            dict(r) for r in conn.execute("SELECT * FROM collection_items").fetchall()
        ],
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)
