"""Thematic categorizer and smart Places & Tools extractor for Raff."""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote_plus

CATEGORY_ORDER = [
    "الذكاء الاصطناعي والوكلاء والأتمتة",
    "البرمجة وهندسة البرمجيات والأمان",
    "تصميم الواجهات والألوان والإبداع البصري",
    "العمارة والعقارات والتصور ثلاثي الأبعاد",
    "التسويق وصناعة المحتوى وريادة الأعمال",
    "المطاعم والكافيهات والطبخ",
    "الخروجات والأماكن والسياحة",
    "هدايا ورياضة ومتفرقات",
    "الموسيقى المحفوظة",
    "محتوى تعذّر الوصول إليه",
]

CATEGORY_KEYWORDS: list[tuple[str, list[str]]] = [
    (
        "العمارة والعقارات والتصور ثلاثي الأبعاد",
        [
            "3d", "render", "d5", "blender", "unreal", "floor plan", "gaussian", "architecture",
            "عقار", "عقارات", "معماري", "عمارة", "شقة", "طوابق",
        ],
    ),
    (
        "تصميم الواجهات والألوان والإبداع البصري",
        [
            "ui", "ux", "color", "palette", "animation", "design", "minimalism", "figma",
            "typography", "تصميم", "الواجهات", "ألوان", "أنيميشن", "جرافيك", "ذوق",
        ],
    ),
    (
        "البرمجة وهندسة البرمجيات والأمان",
        [
            "vibe coding", "system design", "hosting", "security", "audit", "supabase",
            "vercel", "nextjs", "next.js", "capacitor", "database", "backend", "github",
            "python", "javascript", "typescript", "api", "برمجة", "أمان", "ثغرات",
            "استضافة", "تطبيق", "كود", "docker", "ssl", "cors",
        ],
    ),
    (
        "الذكاء الاصطناعي والوكلاء والأتمتة",
        [
            "claude", "chatgpt", "openai", "codex", "gemini", "mcp", "agent", "n8n", "automation",
            "whisper", "prompt", "ai", "llm", "ollama", "davinci", "remotion",
            "ذكاء اصطناعي", "وكيل", "وكلاء", "أتمتة", "برومبت", "مونتاج",
        ],
    ),
    (
        "التسويق وصناعة المحتوى وريادة الأعمال",
        [
            "marketing", "seo", "geo", "aeo", "youtube", "monetization", "whatsapp",
            "ecommerce", "shopify", "business", "startup", "تسويق", "محتوى", "مبيعات",
            "ريادة", "تأسيس شركة", "مايك", "مشاهدات", "متابعين",
        ],
    ),
    (
        "المطاعم والكافيهات والطبخ",
        [
            "cafe", "coffee", "restaurant", "bakery", "pizza", "breakfast", "brunch", "cookie",
            "pasta", "food", "recipe", "مطعم", "كافيه", "فطور", "فطار", "بيتزا",
            "كرواسون", "وصفة", "مطبخ", "طبخ", "مخبوزات", "قهوة",
        ],
    ),
    (
        "الخروجات والأماكن والسياحة",
        [
            "travel", "hotel", "resort", "island", "beach", "hidden gem", "trip", "tour",
            "خروجة", "خروجات", "سياحة", "سفر", "فندق", "منتجع", "شاطئ", "رحلة",
        ],
    ),
    (
        "هدايا ورياضة ومتفرقات",
        [
            "gift", "necklace", "jewelry", "gym", "workout", "football", "sport", "هدية",
            "هدايا", "رياضة", "تمارين", "جيم", "كرة",
        ],
    ),
]

_IGNORED_TOOL_DOMAINS = {
    "instagram.com", "www.instagram.com",
    "facebook.com", "www.facebook.com", "m.facebook.com", "fb.com", "fb.watch",
    "youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be",
    "tiktok.com", "www.tiktok.com", "vm.tiktok.com",
    "x.com", "www.x.com", "twitter.com", "www.twitter.com", "t.co",
    "bit.ly", "linktr.ee", "tinyurl.com",
    "maps.google.com", "www.google.com", "google.com", "maps.app.goo.gl", "goo.gl", "maps.apple.com",
    "wa.me", "whatsapp.com", "www.whatsapp.com", "t.me", "telegram.me",
    "linkedin.com", "www.linkedin.com", "snapchat.com", "threads.net",
}

_MAP_URL_RE = re.compile(
    r"https?://(?:(?:www\.)?google\.[a-z.]+/maps[^\s<>()\"']*|maps\.google\.[a-z.]+[^\s<>()\"']*|maps\.app\.goo\.gl/[^\s<>()\"']+|goo\.gl/maps/[^\s<>()\"']+|maps\.apple\.com/[^\s<>()\"']+)",
    re.IGNORECASE,
)
_REPO_TOOL_RE = re.compile(
    r"https?://(?:"
    r"github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+|"
    r"gitlab\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+|"
    r"(?:www\.)?npmjs\.com/package/(?:@[A-Za-z0-9_.-]+/)?[A-Za-z0-9_.-]+|"
    r"pypi\.org/project/[A-Za-z0-9_.-]+|"
    r"huggingface\.co/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+|"
    r"arxiv\.org/abs/[0-9]+\.[0-9]+(?:v[0-9]+)?"
    r")",
    re.IGNORECASE,
)
_GENERIC_URL_RE = re.compile(r"https?://([A-Za-z0-9.-]+\.[A-Za-z]{2,})(/[^\s<>()\"']*)?", re.IGNORECASE)
_LOC_MARKER_RE = re.compile(
    r"(?:📍|(?:^|[\n|•])\s*(?:location|place|address|المكان|العنوان)\s*[:：])\s*([^\n|•]{3,65})",
    re.IGNORECASE,
)


def _trim_url(url: str) -> str:
    return url.rstrip(".,;:!?)]}\"'»")


def _clean_place_label_from_map_url(url: str) -> str:
    m = re.search(r"[?&](?:q|query)=([^&]+)", url)
    if m:
        from urllib.parse import unquote_plus

        label = unquote_plus(m.group(1)).strip(" ,")
        if label and len(label) <= 70:
            return label
    m_path = re.search(r"/maps/place/([^/?#]+)", url)
    if m_path:
        from urllib.parse import unquote_plus

        return unquote_plus(m_path.group(1)).replace("+", " ").strip()
    return "Google Maps Pin" if "google" in url.lower() or "goo.gl" in url.lower() else "Apple Maps Pin"


def classify_item(item: dict[str, Any]) -> str:
    existing_cat = (item.get("category") or "").strip()
    if existing_cat and existing_cat != "غير مصنف":
        return existing_cat

    if item.get("status") == "unavailable":
        return "محتوى تعذّر الوصول إليه"
    if item.get("platform") == "music":
        return "الموسيقى المحفوظة"

    text = " ".join(
        str(item.get(f) or "")
        for f in ("title", "summary", "caption", "transcript", "owner_name", "owner_username")
    ).lower()

    best_cat = "هدايا ورياضة ومتفرقات"
    best_score = 0
    for cat, keywords in CATEGORY_KEYWORDS:
        score = sum(1 for kw in keywords if kw in text)
        if score > best_score:
            best_score = score
            best_cat = cat
    return best_cat


def make_maps_url(query: str) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"


def extract_entities_for_item(item: dict[str, Any]) -> list[dict[str, Any]]:
    """General-purpose extractor for Places (maps URLs & location markers) and Tools (repos, packages, links)."""
    if item.get("status") == "unavailable" or item.get("platform") == "music":
        return []

    haystack = " ".join(
        str(item.get(f) or "")
        for f in ("title", "summary", "caption", "transcript", "personal_notes")
    )
    source_label = item.get("owner_username") or item.get("owner_name") or item.get("platform") or "archive"
    found: list[dict[str, Any]] = []
    seen_keys: set[tuple[str, str]] = set()
    claimed_urls: set[str] = set()

    def _add(entity_type: str, name: str, subtitle: str, location_or_url: str, maps_url: str = "") -> None:
        clean_name = name.strip(" .،:-/|")
        if len(clean_name) < 2:
            return
        key = (entity_type, clean_name.lower())
        if key in seen_keys:
            return
        seen_keys.add(key)
        found.append(
            {
                "entity_type": entity_type,
                "name": clean_name,
                "subtitle": subtitle,
                "location_or_url": location_or_url,
                "maps_url": maps_url,
            }
        )

    # 1. Google Maps / Apple Maps URLs -> place entities
    for m in _MAP_URL_RE.finditer(haystack):
        map_url = _trim_url(m.group(0))
        claimed_urls.add(map_url.lower())
        label = _clean_place_label_from_map_url(map_url)
        _add("place", label, f"رابط خريطة من @{source_label}", map_url, maps_url=map_url)

    # 2. Explicit location markers (📍, Location:, Place:, Address:, المكان:, العنوان:)
    for m in _LOC_MARKER_RE.finditer(haystack):
        place_name = m.group(1).strip(" .،:-")
        if len(place_name) >= 3 and not place_name.lower().startswith("http"):
            _add(
                "place",
                place_name,
                f"مستخرج من @{source_label}",
                place_name,
                maps_url=make_maps_url(place_name),
            )

    # 3. Developer / AI repo & package URLs -> tool entities
    for m in _REPO_TOOL_RE.finditer(haystack):
        tool_url = _trim_url(m.group(0))
        claimed_urls.add(tool_url.lower())
        low_u = tool_url.lower()
        if "github.com/" in low_u:
            label = tool_url.split("github.com/", 1)[-1].split("/", 2)[:2]
            name = "/".join(label)
            subtitle = "مستودع GitHub مستخرج تلقائياً"
        elif "gitlab.com/" in low_u:
            label = tool_url.split("gitlab.com/", 1)[-1].split("/", 2)[:2]
            name = "/".join(label)
            subtitle = "مستودع GitLab مستخرج تلقائياً"
        elif "npmjs.com/package/" in low_u:
            name = tool_url.split("/package/", 1)[-1].strip("/")
            subtitle = "حزمة npm مستخرجة تلقائياً"
        elif "pypi.org/project/" in low_u:
            name = tool_url.split("/project/", 1)[-1].strip("/")
            subtitle = "حزمة PyPI مستخرجة تلقائياً"
        elif "huggingface.co/" in low_u:
            label = tool_url.split("huggingface.co/", 1)[-1].split("/", 2)[:2]
            name = "/".join(label)
            subtitle = "نموذج/أداة Hugging Face"
        else:
            name = f"arXiv:{tool_url.split('/abs/', 1)[-1].strip('/')}"
            subtitle = "ورقة بحثية arXiv"
        _add("tool", name, subtitle, tool_url)

    # 4. Other non-social external HTTPS URLs in captions/notes -> tool/product entities
    own_url = _trim_url(str(item.get("url") or "")).lower()
    for m in _GENERIC_URL_RE.finditer(haystack):
        full_url = _trim_url(m.group(0))
        low_full = full_url.lower()
        if low_full == own_url or low_full in claimed_urls:
            continue
        if any(low_full.startswith(cu) for cu in claimed_urls):
            continue
        domain = m.group(1).lower()
        bare_domain = domain[4:] if domain.startswith("www.") else domain
        if domain in _IGNORED_TOOL_DOMAINS or bare_domain in _IGNORED_TOOL_DOMAINS:
            continue
        if any(bare_domain.endswith("." + d) for d in _IGNORED_TOOL_DOMAINS):
            continue
        path = (m.group(2) or "").rstrip("/")
        display = bare_domain + (path[:28] if path and path != "/" and len(path) <= 28 else "")
        claimed_urls.add(low_full)
        _add("tool", display, f"رابط أداة/موقع من @{source_label}", full_url)

    return found
