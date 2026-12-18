"""Facebook Saved export parser (ZIP, JSON & HTML)."""

from __future__ import annotations

import json
import zipfile
from io import BytesIO
from typing import Any
from urllib.parse import urlparse
from lxml import html as lxml_html

from ingestion.utils import (
    canonicalize_url,
    clean_text,
    fix_meta_mojibake,
    format_timestamp,
)

_EXCLUDED_ZIP_PREFIXES = (
    "ads_information/",
    "security_and_login_information/",
    "preferences/",
    "personal_information/",
    "messages/",
    "connections/",
    "logged_information/",
)

_SAVED_PATH_MARKERS = (
    "saved_items_and_collections",
    "saved_items",
    "saves_and_collections",
    "saved_collections",
)

_IGNORED_FB_LINK_SNIPPETS = (
    "/ads/library",
    "/help/",
    "/privacy",
    "/policies",
    "/dyi",
    "static.xx.fbcdn",
    "l.facebook.com/l.php",
)


def is_facebook_saved_zip_entry(name: str) -> bool:
    """Return True only for saved-items JSON/HTML files inside a Facebook export ZIP."""
    nl = name.replace("\\", "/").lstrip("./").lower()
    if not nl or nl.endswith("/"):
        return False
    if not (nl.endswith(".json") or nl.endswith(".html") or nl.endswith(".htm")):
        return False
    if any(nl.startswith(prefix) or f"/{prefix}" in nl for prefix in _EXCLUDED_ZIP_PREFIXES):
        return False
    return any(marker in nl for marker in _SAVED_PATH_MARKERS)


def find_facebook_saved_zip_entries(names: list[str]) -> list[str]:
    return [n for n in names if is_facebook_saved_zip_entry(n)]


def _extract_from_label_values(label_values: list[Any]) -> tuple[str, str]:
    url = ""
    title = ""

    def walk(nodes: list[Any]) -> None:
        nonlocal url, title
        for lv in nodes or []:
            if not isinstance(lv, dict):
                continue
            label = (lv.get("label") or "").lower()
            val = fix_meta_mojibake(lv.get("value") or "")
            href = fix_meta_mojibake(lv.get("href") or "")
            if href.startswith("http") and not url:
                url = href
            if val.startswith("http") and (label in ("url", "link", "uri", "website", "") or not url):
                if not url:
                    url = val
            elif label in ("title", "name", "item", "external link title") and val and not title:
                title = val
            if isinstance(lv.get("vec"), list):
                walk(lv["vec"])
            if isinstance(lv.get("dict"), list):
                walk(lv["dict"])

    walk(label_values)
    return url, title


def _infer_fb_type(url: str) -> str:
    low = url.lower()
    if "/reel/" in low or "/reels/" in low or "/watch" in low or "/videos/" in low or "fb.watch" in low:
        return "Video"
    return "Post"


def parse_facebook_json(data: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    entries: list[dict[str, Any]] = []

    if isinstance(data, dict):
        for key in (
            "saves_and_collections",
            "saves_and_collections_v2",
            "saved_items_v2",
            "saved_items",
            "your_saved_items",
        ):
            if isinstance(data.get(key), list):
                entries.extend(data[key])
    elif isinstance(data, list):
        entries = data

    for entry in entries:
        if not isinstance(entry, dict):
            continue
        ts = entry.get("timestamp")
        title = fix_meta_mojibake(entry.get("title") or "")
        url = ""

        # Check label_values format (newer Meta Facebook JSON)
        lv_url, lv_title = _extract_from_label_values(entry.get("label_values") or [])
        if lv_url:
            url = lv_url
        if lv_title and not title:
            title = lv_title

        # Check string_map_data format (Meta Accounts Center JSON)
        smap = entry.get("string_map_data") or {}
        if isinstance(smap, dict):
            for k, v in smap.items():
                if not isinstance(v, dict):
                    continue
                if not ts and v.get("timestamp"):
                    ts = v.get("timestamp")
                href = v.get("href") or ""
                val = fix_meta_mojibake(v.get("value") or "")
                if href.startswith("http") and not url:
                    url = href
                elif val.startswith("http") and not url:
                    url = val
                elif val and not title and k.lower() in ("title", "name", "saved item"):
                    title = val

        # Check attachments format (classic Facebook JSON)
        for att in entry.get("attachments") or []:
            if not isinstance(att, dict):
                continue
            for d in att.get("data") or []:
                if not isinstance(d, dict):
                    continue
                ext = d.get("external_context") or {}
                if ext.get("url") and not url:
                    url = ext["url"]
                if ext.get("name") and not title:
                    title = fix_meta_mojibake(ext["name"])

        if not url:
            continue

        clean_title = clean_text(title) or "منشور فيسبوك محفوظ"
        items.append(
            {
                "platform": "facebook",
                "item_type": _infer_fb_type(url),
                "url": url,
                "canonical_url": canonicalize_url(url),
                "title": clean_title,
                "owner_name": clean_title,
                "owner_username": "",
                "saved_at": format_timestamp(ts),
                "caption": clean_title,
                "status": "ok",
            }
        )
    return items


def _is_valid_saved_href(href: str, *, allow_external: bool = False) -> bool:
    if not href.startswith(("http://", "https://")):
        return False
    low = href.lower()
    if any(bad in low for bad in _IGNORED_FB_LINK_SNIPPETS):
        return False
    host = (urlparse(href).netloc or "").lower()
    if "facebook.com" in host or "fb.watch" in host or "fb.com" in host:
        return True
    return allow_external


def parse_facebook_html(html_text: str) -> list[dict[str, Any]]:
    if not html_text.strip():
        return []
    doc = lxml_html.fromstring(html_text)
    items: list[dict[str, Any]] = []
    seen: set[str] = set()

    # Prefer structured Meta export cards (allows extracting saved_at + external saved links)
    cards = doc.xpath("//main//div[contains(@class, '_a6-g')]") or doc.xpath("//main/div[.//div[contains(@class, '_a6-o')]]")
    if cards:
        for card in cards:
            date_nodes = card.xpath(".//div[contains(@class, '_a6-o')]")
            saved_at = clean_text(date_nodes[-1].text_content()) if date_nodes else ""

            heading_nodes = card.xpath(".//h2 | .//div[contains(@class, '_a6-h')]")
            heading = clean_text(heading_nodes[0].text_content()) if heading_nodes else ""

            href = ""
            link_text = ""
            for a in card.xpath(".//a[@href]"):
                cand = (a.get("href") or "").strip()
                if _is_valid_saved_href(cand, allow_external=True):
                    href = cand
                    link_text = clean_text(a.text_content())
                    break
            if not href:
                continue

            canon = canonicalize_url(href)
            if canon in seen:
                continue
            seen.add(canon)

            label = link_text if link_text and not link_text.startswith("http") else (heading or link_text or "منشور فيسبوك محفوظ")
            caption = heading if heading and heading != label else label
            items.append(
                {
                    "platform": "facebook",
                    "item_type": _infer_fb_type(canon),
                    "url": href,
                    "canonical_url": canon,
                    "title": label[:180],
                    "owner_name": (heading or label)[:100],
                    "owner_username": "",
                    "saved_at": saved_at,
                    "caption": caption,
                    "status": "ok",
                }
            )
        if items:
            return items

    # Fallback for simplified HTML exports
    for a in doc.xpath("//a[@href]"):
        href = (a.get("href") or "").strip()
        if not _is_valid_saved_href(href, allow_external=False):
            continue
        canon = canonicalize_url(href)
        if canon in seen:
            continue
        seen.add(canon)
        label = clean_text(a.text_content()) or "منشور فيسبوك محفوظ"
        items.append(
            {
                "platform": "facebook",
                "item_type": _infer_fb_type(canon),
                "url": href,
                "canonical_url": canon,
                "title": label[:180],
                "owner_name": label[:100],
                "owner_username": "",
                "saved_at": "",
                "caption": label,
                "status": "ok",
            }
        )
    return items


def parse_facebook_zip(raw_bytes: bytes) -> list[dict[str, Any]]:
    """Parse ONLY saved-items files from a Facebook export ZIP (never ads/security/preferences)."""
    items: list[dict[str, Any]] = []
    with zipfile.ZipFile(BytesIO(raw_bytes)) as zf:
        for name in find_facebook_saved_zip_entries(zf.namelist()):
            nl = name.lower()
            text = zf.read(name).decode("utf-8", errors="replace")
            if nl.endswith(".json"):
                try:
                    data = json.loads(text)
                except json.JSONDecodeError:
                    continue
                items.extend(parse_facebook_json(data))
            elif nl.endswith(".html") or nl.endswith(".htm"):
                items.extend(parse_facebook_html(text))
    return items
