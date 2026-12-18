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
            "3d", "render", "d5", "blender", "unreal", "floor plan", "gaussian",
            "عقار", "عقارات", "معماري", "عمارة", "شقة", "طوابق", "navigo", "plinth",
        ],
    ),
    (
        "تصميم الواجهات والألوان والإبداع البصري",
        [
            "ui", "ux", "color", "palette", "animation", "design", "minimalism",
            "تصميم", "الواجهات", "ألوان", "أنيميشن", "جرافيك", "ذوق", "squint",
        ],
    ),
    (
        "البرمجة وهندسة البرمجيات والأمان",
        [
            "vibe coding", "system design", "hosting", "security", "audit", "supabase",
            "vercel", "nextjs", "next.js", "capacitor", "database", "backend", "github",
            "برمجة", "أمان", "ثغرات", "استضافة", "تطبيق", "كود", "docker", "ssl", "cors",
        ],
    ),
    (
        "الذكاء الاصطناعي والوكلاء والأتمتة",
        [
            "claude", "chatgpt", "openai", "codex", "mcp", "agent", "n8n", "automation",
            "whisper", "prompt", "ai", "higgsfield", "davinci", "muse", "remotion",
            "ذكاء اصطناعي", "وكيل", "وكلاء", "أتمتة", "برومبت", "مونتاج",
        ],
    ),
    (
        "التسويق وصناعة المحتوى وريادة الأعمال",
        [
            "marketing", "seo", "geo", "aeo", "youtube", "monetization", "whatsapp",
            "ecommerce", "shopify", "business", "تسويق", "محتوى", "مبيعات", "ريادة",
            "تأسيس شركة", "مايك", "مشاهدات", "متابعين",
        ],
    ),
    (
        "المطاعم والكافيهات والطبخ",
        [
            "cafe", "restaurant", "bakery", "pizza", "breakfast", "brunch", "cookie",
            "pasta", "food", "recipe", "مطعم", "كافيه", "فطور", "فطار", "بيتزا",
            "كرواسون", "وصفة", "مطبخ", "طبخ", "مخبوزات", "بسكوتة",
        ],
    ),
    (
        "الخروجات والأماكن والسياحة",
        [
            "dahab", "nuweiba", "zamalek", "cairo", "egypt", "pyramids", "travel",
            "hotel", "resort", "island", "hidden gem", "خروجة", "خروجات", "سياحة",
            "دهب", "نويبع", "القاهرة", "الزمالك", "المعادي", "سفر", "مزرعة", "الأزهر",
        ],
    ),
    (
        "هدايا ورياضة ومتفرقات",
        [
            "gift", "necklace", "jewelry", "gym", "football", "hat-trick", "هدية",
            "هدايا", "سلسلة", "لؤلؤ", "رياضة", "تمارين", "جيم", "كرة",
        ],
    ),
]

CURATED_PLACES: list[dict[str, str]] = [
    {"match": "ratios", "name": "Ratios Underground Bakery", "subtitle": "مخبز وفطور — المعادي، القاهرة", "query": "Ratios Bakery Maadi Cairo"},
    {"match": "riva lounge", "name": "Riva Lounge Cafe", "subtitle": "كافيه ومطعم على النيل — الزمالك، القاهرة", "query": "Riva Lounge Zamalek Cairo"},
    {"match": "bascota", "name": "Bascota (بسكوتة) — المتحف المصري", "subtitle": "كافيه وأجواء فنية — التحرير، وسط البلد", "query": "Egyptian Museum Tahrir Square Cairo"},
    {"match": "bali island", "name": "Bali Island Zamalek", "subtitle": "مطعم بإحاطة مائية — الزمالك، القاهرة", "query": "Bali Island Zamalek Cairo"},
    {"match": "breadfastbythepyramids", "name": "Breadfast by the Pyramids", "subtitle": "مطعم بإطلالة على الأهرامات — الجيزة", "query": "Breadfast by the Pyramids Giza"},
    {"match": "cairoma", "name": "Cairoma Italian Cuisine", "subtitle": "مطعم إيطالي — وسط البلد، القاهرة", "query": "Cairoma Restaurant Downtown Cairo"},
    {"match": "granita", "name": "Granita — حديقة الأزهر", "subtitle": "كافيه ومطعم — حديقة الأزهر، القاهرة", "query": "Granita Al Azhar Park Cairo"},
    {"match": "lavender_cairo", "name": "Lavender Restaurant & Lounge", "subtitle": "مطعم ولاونج — الزمالك والتجمع الخامس", "query": "Lavender Lounge Zamalek Cairo"},
    {"match": "papa demo", "name": "Papa Demo Pizza", "subtitle": "مطعم بيتزا إيطالية — عباس العقاد، مدينة نصر", "query": "Papa Demo Abbas El Akkad Nasr City Cairo"},
    {"match": "ralph", "name": "Ralph's German Bakery", "subtitle": "مخبز وفطور — دهب، جنوب سيناء", "query": "Ralph's German Bakery Dahab Egypt"},
    {"match": "tim's munch", "name": "Tim's Munch", "subtitle": "فطور وبانكيك على الممشى — دهب", "query": "Tim's Munch Dahab Egypt"},
    {"match": "schoenemann", "name": "Schoenemann's Cafe", "subtitle": "كافيه وفطور على البحر — دهب", "query": "Schoenemann's Cafe Dahab Egypt"},
    {"match": "theplanetxdahab", "name": "The Planet X Dahab", "subtitle": "كافيه بإطلالة بحرية بانورامية — دهب", "query": "The Planet X Dahab Egypt"},
    {"match": "beit_karim", "name": "Beit Karim", "subtitle": "كافيه بوهيمي على الشاطئ — دهب", "query": "Beit Karim Dahab Egypt"},
    {"match": "coffee.and.cotton", "name": "Coffee & Cotton Cafe", "subtitle": "قهوة مختصة ومساحة عمل — دهب", "query": "Coffee and Cotton Dahab Egypt"},
    {"match": "shanti_restaurant", "name": "Shanti Restaurant Dahab", "subtitle": "برانش ووجبات صحية — دهب", "query": "Shanti Restaurant Dahab Egypt"},
    {"match": "beit theresa", "name": "Beit Theresa", "subtitle": "إقامة ومكان مميز — دهب، مصر", "query": "Beit Theresa Dahab Egypt"},
    {"match": "fjord club", "name": "Fjord Club Resort", "subtitle": "منتجع 4 نجوم وملاعب ومزرعة — نويبع", "query": "Fjord Club Nuweiba Egypt"},
    {"match": "شجيع", "name": "مزرعة شجيع", "subtitle": "خروجة ريفية وفطار مفتوح — طريق الإسماعيلية", "query": "مزرعة شجيع طريق مصر الإسماعيلية"},
    {"match": "عبد الظاهر", "name": "ورشة عبد الظاهر لتجليد الكتب (1936)", "subtitle": "حرفة تجليد الكتب اليدوي — خلف الجامع الأزهر", "query": "Abdel Zaher Bookbinding El Azhar Cairo"},
    {"match": "hidden jo", "name": "HIDDEN JO", "subtitle": "مخيم وجلسات شتوية — بدر الجديدة، الأردن", "query": "Badr Al Jadidah Amman Jordan"},
    {"match": "maison69store", "name": "Maison 69 Store", "subtitle": "متجر ومكان غير تقليدي — القاهرة", "query": "Maison 69 Cairo Egypt"},
    {"match": "la viennoise", "name": "La Viennoise", "subtitle": "مكان مميز — القاهرة", "query": "La Viennoise Cairo Egypt"},
    {"match": "boatupclub", "name": "Boat Up Club — Island Hopping", "subtitle": "رحلات بحرية وجزيرة طويلة — البحر الأحمر", "query": "Tawila Island Red Sea Egypt"},
]

CURATED_TOOLS: list[dict[str, str]] = [
    {"match": "lemo opuscar", "name": "Lemo Opuscar (Claude Code)", "subtitle": "99 أسلوب موشن جرافيك وشرح فيديو بالكود (21k+ نجمة GitHub)", "url": "https://github.com/search?q=Lemo+Opuscar"},
    {"match": "metamuse", "name": "Meta Muse AI Agent", "subtitle": "وكيل ذكاء اصطناعي مجاني من Meta", "url": "https://muse.ai"},
    {"match": "/insights", "name": "Claude Code /insights + CLAUDE.md", "subtitle": "تحليل المحادثات واستخراج قواعد دائمة لتوفير التوكنز", "url": "https://docs.anthropic.com"},
    {"match": "flow plan", "name": "Flow Plan", "subtitle": "خريطة تفاعلية لهيكل الكود لمطوري الـ Vibe Coding", "url": "https://github.com/search?q=flow+plan"},
    {"match": "zernio", "name": "Zernio (MCP Social Connector)", "subtitle": "ربط ونشر وأتمتة السوشيال ميديا مع Claude وCodex", "url": "https://zernio.com"},
    {"match": "perplexity", "name": "Claude Connectors (Perplexity / Firecrawl / PostHog / Playwright / Composio)", "subtitle": "أقوى 5 موصّلات لـ Claude لأصحاب المتاجر والأتمتة", "url": "https://composio.dev"},
    {"match": "character studio", "name": "Character Studio", "subtitle": "إنشاء Character Sheet وتغيير عمر الشخصية مع ثبات الملامح", "url": "https://www.google.com/search?q=Character+Studio+AI"},
    {"match": "higgsfield", "name": "Higgsfield AI (Seedance 2.5 & Genjutsu)", "subtitle": "تغيير زوايا الكاميرا 360° والإضاءة والملابس من لقطة واحدة", "url": "https://higgsfield.ai"},
    {"match": "d5 render", "name": "D5 Render — City Tool", "subtitle": "توليد المباني والطرق المحيطة ثلاثية الأبعاد من الخريطة", "url": "https://www.d5render.com"},
    {"match": "plinth", "name": "Plinth (Blender + UE5)", "subtitle": "تحويل Floor Plan أو ملف 3D إلى لعبة تجوال تفاعلية", "url": "https://www.google.com/search?q=Plinth+3D+Unreal+Blender"},
    {"match": "capacitor", "name": "Capacitor", "subtitle": "تحويل تطبيقات الويب إلى تطبيقات موبايل Native (iOS/Android)", "url": "https://capacitorjs.com"},
    {"match": "navigo web", "name": "Navigo Web", "subtitle": "تجربة مبيعات عقارية ثلاثية الأبعاد تفاعلية في المتصفح", "url": "https://www.google.com/search?q=Navigo+Web+Qubit"},
    {"match": "simam spatial", "name": "Simam Spatial AI + 3D Gaussian Splatting", "subtitle": "تحويل لقطات الدرون لمجسم 3D تفاعلي وبحث مكاني للشقق", "url": "https://www.google.com/search?q=3D+Gaussian+Splatting"},
    {"match": "superpowers", "name": "5 Claude Code Skills (Superpowers, Impeccable, Humanizer, Grill Me, Karpathy)", "subtitle": "حزمة مهارات تحوّل Claude Code إلى فريق هندسي متكامل", "url": "https://github.com/search?q=Superpowers+Claude+Code"},
    {"match": "7,000", "name": "Claude Code Security Audit Skill", "subtitle": "فحص ثغرات تطبيقات Vibe Coding والتحقق منها تلقائياً", "url": "https://github.com/search?q=claude+code+security+audit"},
    {"match": "open montage", "name": "Open Montage", "subtitle": "محرر فيديو محلي مفتوح المصدر يتكامل مع Claude وChatGPT (60k+ نجمة)", "url": "https://github.com/search?q=Open+Montage"},
    {"match": "the agent builder", "name": "The Agent Builder", "subtitle": "ربط وكيل ذكاء اصطناعي موحد لواتساب وإنستجرام والموقع", "url": "https://www.google.com/search?q=The+Agent+Builder"},
    {"match": "n8n", "name": "n8n AI Agents + Traces & Skills", "subtitle": "بناء وكلاء ذكاء اصطناعي مع تتبع الخطوات وربط Knowledge", "url": "https://n8n.io"},
    {"match": "surething", "name": "SureThing AI", "subtitle": "بناء موظف سوشيال ميديا ذكي (Vibe Automation) بدون كود", "url": "https://www.google.com/search?q=SureThing+AI"},
    {"match": "davinci", "name": "DaVinci Resolve MCP + Remotion", "subtitle": "تحكم Claude في التايم لاين والمونتاج الصوتي والبصري محلياً", "url": "https://github.com/search?q=davinci+resolve+mcp"},
    {"match": "bullmq", "name": "BullMQ + Backend Indexes", "subtitle": "طوابير المهام الخلفية وفهارس قواعد البيانات لتوسيع تطبيقات Vibe Coding", "url": "https://bullmq.io"},
    {"match": "supabase", "name": "Vibe Coding Stack (Supabase / Vercel / Clerk / Resend / Sentry / Playwright)", "subtitle": "البنية المتكاملة لإطلاق منتجات SaaS بالذكاء الاصطناعي", "url": "https://supabase.com"},
    {"match": "جوس 1", "name": "Goose 1 (Design Taste AI Model)", "subtitle": "نموذج ذكاء اصطناعي مدرّب على الذوق الجمالي وتصميم الواجهات", "url": "https://www.google.com/search?q=Goose+1+design+AI"},
    {"match": "virtual try-on", "name": "Next.js Fashion Virtual Try-On Template", "subtitle": "قالب متجر ملابس بذكاء اصطناعي لتجربة الملابس افتراضياً", "url": "https://nextjs.org"},
]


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
    if item.get("status") == "unavailable" or item.get("platform") == "music":
        return []

    haystack = " ".join(
        str(item.get(f) or "")
        for f in ("title", "summary", "caption", "transcript", "owner_name", "owner_username")
    )
    low = haystack.lower()
    found: list[dict[str, Any]] = []
    seen_names: set[tuple[str, str]] = set()

    for p in CURATED_PLACES:
        if p["match"] in low:
            key = ("place", p["name"])
            if key not in seen_names:
                seen_names.add(key)
                found.append(
                    {
                        "entity_type": "place",
                        "name": p["name"],
                        "subtitle": p["subtitle"],
                        "location_or_url": p["query"],
                        "maps_url": make_maps_url(p["query"]),
                    }
                )

    for t in CURATED_TOOLS:
        if t["match"] in low:
            key = ("tool", t["name"])
            if key not in seen_names:
                seen_names.add(key)
                found.append(
                    {
                        "entity_type": "tool",
                        "name": t["name"],
                        "subtitle": t["subtitle"],
                        "location_or_url": t["url"],
                        "maps_url": "",
                    }
                )

    # Generic fallback extraction for newly imported items (📍 pin locations & GitHub URLs)
    for m in re.finditer(r"📍\s*([^\n|•]{3,65})", haystack):
        place_name = m.group(1).strip(" .،:-")
        if len(place_name) >= 3 and not any(place_name.lower() in n.lower() for _, n in seen_names):
            key = ("place", place_name)
            seen_names.add(key)
            found.append(
                {
                    "entity_type": "place",
                    "name": place_name,
                    "subtitle": f"مستخرج من @{item.get('owner_username') or item.get('platform')}",
                    "location_or_url": place_name,
                    "maps_url": make_maps_url(place_name),
                }
            )

    for m in re.finditer(r"https?://github\.com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", haystack):
        repo_url = m.group(0).rstrip(".,)")
        repo_name = repo_url.split("github.com/")[-1]
        key = ("tool", repo_name)
        if key not in seen_names:
            seen_names.add(key)
            found.append(
                {
                    "entity_type": "tool",
                    "name": repo_name,
                    "subtitle": "مستودع GitHub مستخرج تلقائياً",
                    "location_or_url": repo_url,
                    "maps_url": "",
                }
            )

    return found
