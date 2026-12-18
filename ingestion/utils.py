"""URL canonicalization, Meta mojibake fixing, and platform detection."""

from __future__ import annotations

import hashlib
import re
from datetime import datetime, timezone
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse


def fix_meta_mojibake(text: str | None) -> str:
    """Fix Meta JSON export UTF-8-encoded-as-latin1 mojibake if present."""
    if not text:
        return ""
    try:
        return text.encode("latin-1").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return text


def clean_text(text: str | None) -> str:
    if not text:
        return ""
    text = text.replace("\u2068", "").replace("\u2069", "").replace("\r\n", "\n")
    lines = [line.strip() for line in text.split("\n")]
    return "\n".join(lines).strip()


def format_timestamp(ts: int | float | str | None) -> str:
    if ts is None or ts == "":
        return ""
    if isinstance(ts, (int, float)):
        try:
            return datetime.fromtimestamp(float(ts), tz=timezone.utc).strftime("%b %d, %Y %I:%M %p")
        except (OSError, ValueError):
            return str(ts)
    return str(ts).strip()


def canonicalize_url(url: str) -> str:
    url = (url or "").strip()
    if not url:
        return ""
    if url.startswith("music://"):
        return url
    parsed = urlparse(url)
    scheme = parsed.scheme.lower() or "https"
    netloc = parsed.netloc.lower()
    path = parsed.path

    # Normalize YouTube short URLs
    if netloc in ("youtu.be", "www.youtu.be"):
        vid = path.strip("/").split("/")[0]
        if vid:
            return f"https://www.youtube.com/watch?v={vid}"

    if netloc in ("m.youtube.com", "youtube.com", "www.youtube.com"):
        netloc = "www.youtube.com"
        qs = parse_qs(parsed.query)
        if path == "/watch" and "v" in qs:
            return f"https://www.youtube.com/watch?v={qs['v'][0]}"
        if path.startswith("/shorts/"):
            vid = path.split("/shorts/")[-1].strip("/")
            return f"https://www.youtube.com/watch?v={vid}"

    # Normalize Instagram & Facebook domains and strip tracking query params
    if netloc in ("m.instagram.com", "instagram.com", "www.instagram.com"):
        netloc = "www.instagram.com"
        path = re.sub(r"/+$", "", path) + "/"
        return urlunparse(("https", netloc, path, "", "", ""))

    if netloc in ("m.facebook.com", "facebook.com", "www.facebook.com", "fb.watch"):
        if netloc == "m.facebook.com":
            netloc = "www.facebook.com"

    qs = parse_qs(parsed.query)
    filtered_qs = {
        k: v
        for k, v in qs.items()
        if not k.startswith("utm_")
        and k not in ("igsh", "igshid", "fbclid", "si", "ref", "feature")
    }
    query_str = urlencode(filtered_qs, doseq=True)
    clean_path = path.rstrip("/") or "/"
    return urlunparse((scheme, netloc, clean_path, "", query_str, ""))


def make_music_canonical_url(title: str, artist: str, saved_at: str) -> str:
    digest = hashlib.sha1(f"{title}|{artist}|{saved_at}".encode("utf-8")).hexdigest()[:12]
    return f"music://{digest}"


def detect_platform_from_url(url: str) -> str:
    low = (url or "").lower()
    if low.startswith("music://"):
        return "music"
    if "instagram.com" in low or "instagr.am" in low:
        return "instagram"
    if "facebook.com" in low or "fb.watch" in low or "fb.com" in low:
        return "facebook"
    if "youtube.com" in low or "youtu.be" in low:
        return "youtube"
    return "web"
