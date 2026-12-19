"""Unified ingestion router with automatic format detection, deduplication, and categorization."""

from __future__ import annotations

import json
import sqlite3
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

from backend.categorizer import classify_item, extract_entities_for_item
from backend.database import restore_raff_backup, upsert_entities, upsert_item
from ingestion.facebook import (
    find_facebook_saved_zip_entries,
    parse_facebook_html,
    parse_facebook_json,
    parse_facebook_zip,
)
from ingestion.instagram import (
    load_progress_map,
    parse_instagram_json,
    parse_instagram_saved_music_html,
    parse_instagram_saved_posts_html,
    parse_instagram_zip,
)
from ingestion.manual import parse_pdf_bytes, parse_text_or_markdown
from ingestion.youtube import parse_youtube_csv, parse_youtube_json

MAX_ZIP_ENTRIES = 5000
MAX_ZIP_UNCOMPRESSED_BYTES = 250 * 1024 * 1024  # 250 MB safety guard against Zip Bombs


def _validate_zip_safety(zf: zipfile.ZipFile) -> list[str]:
    infos = zf.infolist()
    if len(infos) > MAX_ZIP_ENTRIES:
        raise ValueError(
            f"عدد الملفات داخل الأرشيف يتجاوز الحد الآمن ({MAX_ZIP_ENTRIES}) / ZIP exceeds safe entry limit."
        )
    total_size = 0
    names: list[str] = []
    for info in infos:
        name = info.filename
        norm = name.replace("\\", "/")
        parts = [p for p in norm.split("/") if p]
        if norm.startswith("/") or ".." in parts or (parts and ":" in parts[0]):
            raise ValueError(
                "مسار غير آمن داخل ملف ZIP / Unsafe path traversal entry detected in ZIP archive."
            )
        total_size += max(0, int(info.file_size))
        if total_size > MAX_ZIP_UNCOMPRESSED_BYTES:
            raise ValueError(
                "الحجم غير المضغوط لأرشيف ZIP يتجاوز الحد الآمن (250 ميجابايت) / Uncompressed ZIP size exceeds 250 MB safety limit."
            )
        names.append(name)
    return names


def _commit_parsed_items(conn: sqlite3.Connection, parsed: list[dict[str, Any]]) -> dict[str, Any]:
    inserted = 0
    updated = 0
    skipped = 0
    entities_added = 0
    touched_ids: list[int] = []

    for item in parsed:
        if not item.get("canonical_url"):
            skipped += 1
            continue
        item["category"] = classify_item(item)
        item_id, action = upsert_item(conn, item)
        if action == "inserted":
            inserted += 1
        elif action == "updated":
            updated += 1
        else:
            skipped += 1
        touched_ids.append(item_id)

        entities = extract_entities_for_item(item)
        if entities:
            entities_added += upsert_entities(conn, item_id, entities)

    conn.commit()
    return {
        "parsed_total": len(parsed),
        "imported": inserted,
        "updated": updated,
        "skipped": skipped,
        "entities_extracted": entities_added,
        "item_ids": touched_ids[:50],
    }


def ingest_bytes(
    conn: sqlite3.Connection,
    filename: str,
    raw_bytes: bytes,
    *,
    platform_hint: str = "auto",
    progress_path: Path | None = None,
) -> dict[str, Any]:
    low = filename.lower()
    parsed: list[dict[str, Any]] = []
    detected_format = "unknown"
    warning_ar = ""
    warning_en = ""

    if low.endswith(".zip"):
        # Inspect zip filenames with Zip Bomb / path-traversal safety guard
        with zipfile.ZipFile(BytesIO(raw_bytes)) as zf:
            namelist = _validate_zip_safety(zf)
            names_low = " ".join(namelist).lower()
        is_instagram_zip = (
            "your_instagram_activity" in names_low
            or "saved_posts" in names_low
            or platform_hint == "instagram"
        )
        is_facebook_zip = (
            bool(find_facebook_saved_zip_entries(namelist))
            or "your_facebook_activity" in names_low
            or "files/fb_logo.png" in names_low
            or "your_facebook_activity_history" in names_low
            or platform_hint == "facebook"
        )
        if is_instagram_zip and platform_hint != "facebook":
            detected_format = "instagram_zip"
            parsed = parse_instagram_zip(raw_bytes)
        elif is_facebook_zip:
            detected_format = "facebook_zip"
            saved_entries = find_facebook_saved_zip_entries(namelist)
            if saved_entries:
                parsed = parse_facebook_zip(raw_bytes)
            else:
                parsed = []
                warning_ar = (
                    "هذا الأرشيف لا يحتوي على قسم المحفوظات (saved_items_and_collections). "
                    "تأكد عند تنزيل بيانات فيسبوك من اختيار «العناصر المحفوظة والمجموعات / Saved items and collections»."
                )
                warning_en = (
                    "This Facebook ZIP archive does not contain a Saved items and collections folder "
                    "(saved_items_and_collections). Re-export with 'Saved items and collections' selected."
                )
        else:
            detected_format = "instagram_zip"
            parsed = parse_instagram_zip(raw_bytes)

    elif low.endswith(".json"):
        data = json.loads(raw_bytes.decode("utf-8", errors="replace"))
        if (
            isinstance(data, dict)
            and isinstance(data.get("items"), list)
            and any(k in data for k in ("extracted_entities", "todos", "collection_items"))
        ):
            restored = restore_raff_backup(conn, data)
            restored["format"] = "raff_backup"
            restored["filename"] = filename
            return restored
        if isinstance(data, dict) and any(
            k in data for k in ("items", "saved_items", "saved_saved_media", "saved_saved_music")
        ):
            detected_format = "instagram_json"
            progress_map = load_progress_map(progress_path)
            parsed = parse_instagram_json(data, progress_items=progress_map)
        elif isinstance(data, dict) and any(
            k in data for k in ("saves_and_collections", "saves_and_collections_v2", "saved_items_v2")
        ):
            detected_format = "facebook_json"
            parsed = parse_facebook_json(data)
        else:
            detected_format = "youtube_json"
            parsed = parse_youtube_json(data)
            if not parsed and platform_hint == "facebook":
                parsed = parse_facebook_json(data)

    elif low.endswith(".html") or low.endswith(".htm"):
        text = raw_bytes.decode("utf-8", errors="replace")
        if "saved_music" in low or "Saved music" in text:
            detected_format = "instagram_music_html"
            parsed = parse_instagram_saved_music_html(text)
        elif "instagram.com/" in text and ("Saved posts" in text or "_a6_q" in text or platform_hint == "instagram"):
            detected_format = "instagram_posts_html"
            parsed = parse_instagram_saved_posts_html(text)
        else:
            detected_format = "facebook_html"
            parsed = parse_facebook_html(text)

    elif low.endswith(".csv"):
        detected_format = "youtube_csv"
        parsed = parse_youtube_csv(raw_bytes.decode("utf-8", errors="replace"))

    elif low.endswith(".pdf"):
        detected_format = "pdf"
        parsed = parse_pdf_bytes(raw_bytes, platform_hint=platform_hint)

    else:
        detected_format = "text_or_markdown"
        parsed = parse_text_or_markdown(
            raw_bytes.decode("utf-8", errors="replace"), platform_hint=platform_hint
        )

    result = _commit_parsed_items(conn, parsed)
    result["format"] = detected_format
    result["filename"] = filename
    if warning_ar or warning_en:
        result["warning_ar"] = warning_ar
        result["warning_en"] = warning_en
    return result


def ingest_urls_text(
    conn: sqlite3.Connection, text: str, *, platform_hint: str = "auto"
) -> dict[str, Any]:
    parsed = parse_text_or_markdown(text, platform_hint=platform_hint)
    result = _commit_parsed_items(conn, parsed)
    result["format"] = "manual_urls"
    return result
