"""Manual URL lists, Markdown checklists, and PDF link/text importer."""

from __future__ import annotations

import re
from io import BytesIO
from typing import Any

from pypdf import PdfReader

from ingestion.utils import canonicalize_url, clean_text, detect_platform_from_url

URL_RE = re.compile(r"https?://[^\s<>\"'\)\]]+")
MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")


def parse_text_or_markdown(text: str, platform_hint: str | None = None) -> list[dict[str, Any]]:
    items: list[dict[str, Any]] = []
    seen: set[str] = set()

    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue

        md_matches = MD_LINK_RE.findall(stripped)
        if md_matches:
            for label, url in md_matches:
                canon = canonicalize_url(url)
                if not canon or canon in seen:
                    continue
                seen.add(canon)
                plat = platform_hint if platform_hint and platform_hint != "auto" else detect_platform_from_url(canon)
                items.append(
                    {
                        "platform": plat,
                        "item_type": "Reel" if "/reel/" in canon else ("Video" if plat == "youtube" else "Link"),
                        "url": url,
                        "canonical_url": canon,
                        "title": clean_text(label)[:180],
                        "owner_name": clean_text(label)[:80],
                        "caption": clean_text(stripped),
                        "status": "ok",
                    }
                )
            continue

        for url in URL_RE.findall(stripped):
            url_clean = url.rstrip(".,;:!?")
            canon = canonicalize_url(url_clean)
            if not canon or canon in seen:
                continue
            seen.add(canon)
            plat = platform_hint if platform_hint and platform_hint != "auto" else detect_platform_from_url(canon)
            context = clean_text(stripped.replace(url_clean, "").strip(" -•*|:"))
            items.append(
                {
                    "platform": plat,
                    "item_type": "Reel" if "/reel/" in canon else ("Video" if plat == "youtube" else "Link"),
                    "url": url_clean,
                    "canonical_url": canon,
                    "title": context[:140] or canon,
                    "caption": context,
                    "status": "ok",
                }
            )
    return items


def parse_pdf_bytes(raw_bytes: bytes, platform_hint: str | None = None) -> list[dict[str, Any]]:
    reader = PdfReader(BytesIO(raw_bytes))
    items: list[dict[str, Any]] = []
    seen: set[str] = set()

    for page_idx, page in enumerate(reader.pages, start=1):
        page_text = clean_text(page.extract_text() or "")
        # Extract clickable URI annotations from PDF
        annots = page.get("/Annots") or []
        for annot_ref in annots:
            try:
                annot = annot_ref.get_object()
                action = annot.get("/A") or {}
                uri = str(action.get("/URI") or "").strip()
                if not uri.startswith("http"):
                    continue
                canon = canonicalize_url(uri)
                if canon in seen:
                    continue
                seen.add(canon)
                plat = platform_hint if platform_hint and platform_hint != "auto" else detect_platform_from_url(canon)
                items.append(
                    {
                        "platform": plat,
                        "item_type": "Reel" if "/reel/" in canon else ("Video" if plat == "youtube" else "Link"),
                        "url": uri,
                        "canonical_url": canon,
                        "title": f"رابط مستخرج من PDF (صفحة {page_idx})",
                        "caption": page_text[:400],
                        "status": "ok",
                    }
                )
            except Exception:
                continue

        # Also scan raw URLs inside page text
        for it in parse_text_or_markdown(page_text, platform_hint=platform_hint):
            if it["canonical_url"] not in seen:
                seen.add(it["canonical_url"])
                items.append(it)

    return items
