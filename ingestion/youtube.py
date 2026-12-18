"""YouTube Takeout CSV/JSON and playlist URLs parser."""

from __future__ import annotations

import csv
import io
import json
from typing import Any

from ingestion.utils import canonicalize_url, clean_text


def parse_youtube_csv(csv_text: str) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    reader = csv.DictReader(io.StringIO(csv_text))
    for row in reader:
        norm_row = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k}
        vid = norm_row.get("video id") or norm_row.get("videoid") or norm_row.get("id") or ""
        url = norm_row.get("url") or norm_row.get("video url") or ""
        if not url and vid:
            url = f"https://www.youtube.com/watch?v={vid}"
        if not url:
            continue
        title = clean_text(norm_row.get("title") or norm_row.get("video title") or "")
        channel = clean_text(norm_row.get("channel") or norm_row.get("author") or norm_row.get("uploader") or "")
        saved_at = clean_text(
            norm_row.get("playlist video creation timestamp")
            or norm_row.get("time added")
            or norm_row.get("saved_at")
            or ""
        )
        items.append(
            {
                "platform": "youtube",
                "item_type": "Video",
                "url": url,
                "canonical_url": canonicalize_url(url),
                "shortcode": vid,
                "title": title or f"YouTube Video ({vid})",
                "owner_name": channel,
                "owner_username": channel,
                "saved_at": saved_at,
                "caption": title,
                "status": "ok",
            }
        )
    return items


def parse_youtube_json(data: Any) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    entries = data if isinstance(data, list) else data.get("items", []) if isinstance(data, dict) else []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        url = entry.get("url") or entry.get("titleUrl") or ""
        snippet = entry.get("snippet") or {}
        vid = entry.get("videoId") or snippet.get("resourceId", {}).get("videoId") or ""
        if not url and vid:
            url = f"https://www.youtube.com/watch?v={vid}"
        if not url:
            continue
        title = clean_text(entry.get("title") or snippet.get("title") or "")
        channel = clean_text(
            entry.get("channel")
            or snippet.get("videoOwnerChannelTitle")
            or (entry.get("subtitles") or [{}])[0].get("name", "")
        )
        saved_at = clean_text(entry.get("time") or snippet.get("publishedAt") or "")
        items.append(
            {
                "platform": "youtube",
                "item_type": "Video",
                "url": url,
                "canonical_url": canonicalize_url(url),
                "shortcode": vid,
                "title": title or "فيديو يوتيوب",
                "owner_name": channel,
                "owner_username": channel,
                "saved_at": saved_at,
                "caption": clean_text(snippet.get("description") or title),
                "status": "ok",
            }
        )
    return items
