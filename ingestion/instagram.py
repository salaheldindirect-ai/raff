"""Instagram export parser (ZIP, HTML, JSON, and pre-enriched Raff/analyzer JSON)."""

from __future__ import annotations

import json
import re
import zipfile
from io import BytesIO
from pathlib import Path
from typing import Any

from lxml import html as lxml_html

from ingestion.utils import (
    canonicalize_url,
    clean_text,
    fix_meta_mojibake,
    format_timestamp,
    make_music_canonical_url,
)


def _infer_ig_type(url: str) -> str:
    if "/reel/" in url or "/reels/" in url:
        return "Reel"
    if "/p/" in url:
        return "Post"
    if "/tv/" in url:
        return "IGTV"
    return "Post"


def _extract_shortcode(url: str) -> str:
    m = re.search(r"/(?:reel|reels|p|tv)/([^/?#]+)", url)
    return m.group(1) if m else ""


def parse_instagram_saved_posts_html(html_text: str) -> list[dict[str, Any]]:
    doc = lxml_html.fromstring(html_text)
    cards = doc.xpath("//main/div")
    items: list[dict[str, Any]] = []
    for card in cards:
        date_nodes = card.xpath("./div[contains(@class, '_a6-o')]")
        saved_at = clean_text(date_nodes[-1].text_content()) if date_nodes else ""

        url = ""
        for a in card.xpath(".//a[@href]"):
            href = (a.get("href") or "").strip()
            if "instagram.com/" in href:
                url = href
                break
        if not url:
            continue

        caption = ""
        for tr in card.xpath(".//table/tr"):
            tds = tr.xpath("./td")
            if len(tds) == 2 and clean_text(tds[0].text_content()) == "Caption":
                caption = clean_text(tds[1].text_content())
                break

        owner_name = ""
        owner_username = ""
        owner_sections = card.xpath(".//h2[normalize-space()='Owner']/following-sibling::div[1]")
        if owner_sections:
            for tr in owner_sections[0].xpath(".//tr"):
                tds = tr.xpath("./td")
                if len(tds) == 2:
                    key = clean_text(tds[0].text_content())
                    val = clean_text(tds[1].text_content())
                    if key == "Name":
                        owner_name = val
                    elif key == "Username":
                        owner_username = val

        items.append(
            {
                "platform": "instagram",
                "item_type": _infer_ig_type(url),
                "url": url,
                "canonical_url": canonicalize_url(url),
                "shortcode": _extract_shortcode(url),
                "title": f"{owner_name or owner_username}".strip(),
                "owner_name": owner_name,
                "owner_username": owner_username,
                "saved_at": saved_at,
                "caption": caption,
                "status": "ok",
            }
        )
    return items


def parse_instagram_saved_music_html(html_text: str) -> list[dict[str, Any]]:
    doc = lxml_html.fromstring(html_text)
    cards = doc.xpath("//main/div")
    music_items: list[dict[str, Any]] = []
    for card in cards:
        date_nodes = card.xpath("./div[contains(@class, '_a6-o')]")
        saved_at = clean_text(date_nodes[-1].text_content()) if date_nodes else ""
        title = ""
        artist = ""
        for tr in card.xpath(".//table/tr"):
            tds = tr.xpath("./td")
            if len(tds) == 2:
                key = clean_text(tds[0].text_content())
                val = clean_text(tds[1].text_content())
                if key == "Title":
                    title = val
                elif key == "Artist":
                    artist = val

        title_clean = title or "مقطع صوتي بدون عنوان"
        artist_clean = artist or "غير متوفر"
        canon = make_music_canonical_url(title_clean, artist_clean, saved_at)
        music_items.append(
            {
                "platform": "music",
                "item_type": "Music",
                "url": canon,
                "canonical_url": canon,
                "title": title_clean,
                "owner_name": artist_clean,
                "owner_username": "",
                "saved_at": saved_at,
                "category": "الموسيقى المحفوظة",
                "summary": f"مقطع موسيقي محفوظ: {title_clean} — {artist_clean}.",
                "status": "ok",
            }
        )
    return music_items


def parse_instagram_json(data: Any, progress_items: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []

    # Case 1: Pre-enriched summarized_items.json or links.json
    if isinstance(data, dict) and ("items" in data or "saved_items" in data):
        raw_list = data.get("items") or data.get("saved_items") or []
        for entry in raw_list:
            url = entry.get("url", "")
            if not url:
                continue
            item_id_str = str(entry.get("id", ""))
            prog = (progress_items or {}).get(item_id_str, {})
            caption = clean_text(prog.get("effective_caption") or entry.get("html_caption") or entry.get("caption") or "")
            transcript = clean_text(prog.get("transcript") or entry.get("transcript") or "")
            status = entry.get("status") or prog.get("status") or "ok"
            summary = clean_text(entry.get("summary") or "")
            if status == "unavailable" and not summary:
                summary = "تعذّر الوصول للمحتوى"

            items.append(
                {
                    "platform": "instagram",
                    "item_type": entry.get("type") or _infer_ig_type(url),
                    "url": url,
                    "canonical_url": canonicalize_url(url),
                    "shortcode": entry.get("shortcode") or _extract_shortcode(url),
                    "title": clean_text(prog.get("title") or entry.get("owner_name") or entry.get("owner_username") or ""),
                    "owner_name": clean_text(entry.get("owner_name") or prog.get("owner_name") or ""),
                    "owner_username": clean_text(entry.get("owner_username") or prog.get("owner_username") or ""),
                    "saved_at": clean_text(entry.get("saved_at") or prog.get("saved_at") or ""),
                    "duration_seconds": entry.get("duration") or prog.get("duration"),
                    "category": clean_text(entry.get("category") or "غير مصنف"),
                    "summary": summary,
                    "caption": caption,
                    "transcript": transcript,
                    "transcript_language": entry.get("transcript_language") or prog.get("transcript_language") or "",
                    "status": status,
                }
            )

        for m in data.get("saved_music") or []:
            title_clean = clean_text(m.get("title")) or "مقطع صوتي بدون عنوان"
            artist_clean = clean_text(m.get("artist")) or "غير متوفر"
            saved_at = clean_text(m.get("saved_at"))
            canon = make_music_canonical_url(title_clean, artist_clean, saved_at)
            items.append(
                {
                    "platform": "music",
                    "item_type": "Music",
                    "url": canon,
                    "canonical_url": canon,
                    "title": title_clean,
                    "owner_name": artist_clean,
                    "owner_username": "",
                    "saved_at": saved_at,
                    "category": "الموسيقى المحفوظة",
                    "summary": f"مقطع موسيقي محفوظ: {title_clean} — {artist_clean}.",
                    "status": "ok",
                }
            )
        return items

    # Case 2: Official Meta Instagram JSON export (saved_saved_media)
    if isinstance(data, dict) and "saved_saved_media" in data:
        for entry in data.get("saved_saved_media") or []:
            title = fix_meta_mojibake(entry.get("title", ""))
            smap = entry.get("string_map_data") or {}
            saved_on = smap.get("Saved on") or {}
            href = saved_on.get("href") or ""
            if not href:
                continue
            ts = saved_on.get("timestamp")
            items.append(
                {
                    "platform": "instagram",
                    "item_type": _infer_ig_type(href),
                    "url": href,
                    "canonical_url": canonicalize_url(href),
                    "shortcode": _extract_shortcode(href),
                    "title": title,
                    "owner_name": title,
                    "owner_username": title,
                    "saved_at": format_timestamp(ts),
                    "status": "ok",
                }
            )
        return items

    # Case 3: Official Meta saved_music.json
    if isinstance(data, dict) and "saved_saved_music" in data:
        for entry in data.get("saved_saved_music") or []:
            smap = entry.get("string_map_data") or {}
            title_clean = fix_meta_mojibake((smap.get("Title") or {}).get("value") or entry.get("title") or "مقطع صوتي")
            artist_clean = fix_meta_mojibake((smap.get("Artist") or {}).get("value") or "غير متوفر")
            saved_at = format_timestamp((smap.get("Saved on") or {}).get("timestamp"))
            canon = make_music_canonical_url(title_clean, artist_clean, saved_at)
            items.append(
                {
                    "platform": "music",
                    "item_type": "Music",
                    "url": canon,
                    "canonical_url": canon,
                    "title": title_clean,
                    "owner_name": artist_clean,
                    "owner_username": "",
                    "saved_at": saved_at,
                    "category": "الموسيقى المحفوظة",
                    "summary": f"مقطع موسيقي محفوظ: {title_clean} — {artist_clean}.",
                    "status": "ok",
                }
            )
    return items


def parse_instagram_zip(raw_bytes: bytes) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    with zipfile.ZipFile(BytesIO(raw_bytes)) as zf:
        for name in zf.namelist():
            low = name.lower()
            if low.endswith("saved_posts.html"):
                text = zf.read(name).decode("utf-8", errors="replace")
                items.extend(parse_instagram_saved_posts_html(text))
            elif low.endswith("saved_music.html"):
                text = zf.read(name).decode("utf-8", errors="replace")
                items.extend(parse_instagram_saved_music_html(text))
            elif low.endswith("saved_posts.json") or low.endswith("saved_music.json"):
                data = json.loads(zf.read(name).decode("utf-8", errors="replace"))
                items.extend(parse_instagram_json(data))
    return items


def load_progress_map(progress_path: Path | None) -> dict[str, Any]:
    if not progress_path or not progress_path.exists():
        return {}
    try:
        data = json.loads(progress_path.read_text(encoding="utf-8"))
        return data.get("items") or {}
    except (OSError, json.JSONDecodeError):
        return {}
