"""Deep Arabic/English Search Engine for Raff.

Features:
- Arabic diacritics stripping, Alef/Ta-Marbuta/Alif-Maqsura normalization, leading 'ال' stripping
- Bilingual Arabic/English stopword removal
- Bilingual synonym expansion (e.g. كلود <-> claude, فطار <-> فطور <-> breakfast)
- Multi-field weighted scoring across title, summary, caption, transcript, notes, and extracted entities
- Contextual snippet extraction from transcripts/captions around matched terms
"""

from __future__ import annotations

import re
import sqlite3
from typing import Any

ARABIC_STOPWORDS = {
    "ما", "هي", "هو", "هم", "هن", "في", "من", "على", "عن", "الي", "الى", "اللي",
    "الذي", "التي", "الذين", "عايز", "عاوز", "اريد", "اقترح", "اقترحلي", "افضل",
    "احسن", "اهم", "كيف", "ازاي", "هل", "كل", "شو", "ايه", "ده", "دي", "دا",
    "لي", "لنا", "لك", "مع", "او", "و", "ثم", "ان", "انا", "انت", "اذا", "لو",
    "عند", "عندي", "فيديوهات", "فيديو", "منشور", "منشورات", "ريلز", "حاجات", "حاجة",
    "اشياء", "شيء", "ممكن", "تقدر", "قولي", "هات", "وريني", "ابحث", "دور", "محفوظه",
    "محفوظ", "محفوظات", "المحفوظه", "المحفوظات", "لدي", "بشكل", "جدا", "بس", "كان",
}

ENGLISH_STOPWORDS = {
    "what", "is", "are", "was", "were", "the", "a", "an", "for", "about", "with",
    "best", "top", "good", "great", "show", "give", "tell", "me", "my", "i", "you",
    "your", "saved", "find", "search", "any", "and", "or", "in", "on", "at", "of",
    "to", "from", "how", "do", "did", "does", "can", "could", "should", "would",
    "videos", "video", "posts", "post", "reels", "reel", "items", "item", "list",
    "which", "where", "there", "have", "has", "all", "some", "that", "this", "these",
}

RAW_SYNONYM_GROUPS: list[set[str]] = [
    {"claude", "كلود", "anthropic"},
    {"chatgpt", "gpt", "شات", "تشات"},
    {"ai", "ذكاء", "اصطناعي", "صناعي"},
    {"breakfast", "brunch", "فطار", "فطور", "افطار"},
    {"restaurant", "restaurants", "cafe", "cafes", "food", "bakery", "pizza", "pasta", "مطعم", "مطاعم", "كافيه", "كافيهات", "اكل", "مخبوزات", "بيتزا", "طبخ", "باستا"},
    {"coding", "vibe", "code", "dev", "developer", "programming", "software", "nextjs", "supabase", "برمجه", "كود", "تطوير", "تطبيق", "تطبيقات", "موقع", "مواقع", "سوفتوير"},
    {"security", "audit", "ssl", "cors", "https", "vulnerability", "امان", "امن", "ثغره", "ثغرات", "حمايه", "اختراق"},
    {"design", "ui", "ux", "color", "colors", "palette", "palettes", "animation", "تصميم", "الوان", "لون", "واجهات", "انيميشن", "جرافيك", "ذوق"},
    {"video", "editing", "motion", "davinci", "montage", "remotion", "مونتاج", "فيديو", "موشن", "تحرير"},
    {"3d", "render", "blender", "unreal", "architecture", "real estate", "عماره", "عقار", "عقارات", "ثري", "معماري"},
    {"agent", "agents", "mcp", "n8n", "automation", "وكيل", "وكلاء", "اتمته", "موظف", "مهارات", "skills"},
    {"marketing", "seo", "geo", "aeo", "youtube", "whatsapp", "business", "تسويق", "محتوي", "يوتيوب", "واتساب", "مبيعات", "اعمال", "رياده"},
    {"hosting", "docker", "aws", "digitalocean", "hostinger", "استضافه", "هوستنج", "سيرفر"},
    {"travel", "resort", "island", "hidden", "gem", "سفر", "خروجه", "خروجات", "سياحه", "فندق", "منتجع"},
    {"spot", "spots", "place", "places", "مكان", "اماكن"},
    {"gift", "gifts", "necklace", "pearl", "هديه", "هدايا", "سلسله", "لؤلؤ"},
    {"mic", "microphone", "audio", "مايك", "مايكات", "مايكروفون", "صوت"},
]


def normalize_text(text: str | None) -> str:
    if not text:
        return ""
    s = str(text).lower()
    s = re.sub(r"[\u064B-\u065F\u0670\u0640]", "", s)
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا")
    s = s.replace("ة", "ه").replace("ى", "ي")
    # Strip Arabic & Latin punctuation including ؟ ، ؛
    s = re.sub(r"[؟،؛«»“”\"'`~!@#$%^&*()_+=\-\[\]{};:,.<>/?\\|]+", " ", s)
    s = re.sub(r"[^\w\u0621-\u064A]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()


def _strip_al(token: str) -> str:
    if len(token) >= 4 and token.startswith("ال") and re.search(r"[\u0600-\u06FF]", token):
        return token[2:]
    return token


# Pre-build normalized synonym lookup
TERM_TO_SYNONYMS: dict[str, set[str]] = {}
for grp in RAW_SYNONYM_GROUPS:
    norm_grp: set[str] = set()
    for term in grp:
        nt = normalize_text(term)
        if nt:
            norm_grp.add(nt)
            stripped = _strip_al(nt)
            if stripped:
                norm_grp.add(stripped)
    for t in norm_grp:
        TERM_TO_SYNONYMS.setdefault(t, set()).update(norm_grp)


def extract_query_terms(query: str) -> tuple[list[str], list[set[str]]]:
    """Return (primary_terms, concept_groups) after stopword removal and bilingual synonym expansion."""
    norm_q = normalize_text(query)
    if not norm_q:
        return [], []

    raw_tokens = norm_q.split()
    primary: list[str] = []
    concepts: list[set[str]] = []
    seen_concepts: list[frozenset[str]] = []

    for tok in raw_tokens:
        if len(tok) < 2:
            continue
        stripped = _strip_al(tok)
        if tok in ARABIC_STOPWORDS or stripped in ARABIC_STOPWORDS or tok in ENGLISH_STOPWORDS:
            continue

        variants = {tok, stripped}
        for v in list(variants):
            if v in TERM_TO_SYNONYMS:
                variants.update(TERM_TO_SYNONYMS[v])

        # Also handle plural/singular small variations
        if stripped.endswith("s") and len(stripped) > 4:
            variants.add(stripped[:-1])

        key = frozenset(variants)
        if key not in seen_concepts:
            seen_concepts.append(key)
            concepts.append(variants)
        if tok not in primary:
            primary.append(tok)

    # Fallback if user entered only stopwords
    if not concepts and raw_tokens:
        for tok in raw_tokens:
            if len(tok) >= 2:
                concepts.append({tok, _strip_al(tok)})
                primary.append(tok)

    return primary, concepts


def extract_best_snippet(text: str | None, terms: set[str], max_len: int = 240) -> str:
    """Find the most relevant excerpt inside transcript/caption around matched terms."""
    if not text:
        return ""
    clean = re.sub(r"\s+", " ", text).strip()
    if len(clean) <= max_len:
        return clean

    low_clean = clean.lower()
    best_pos = -1

    # First check direct substring positions in original text, then normalized scan
    for t in sorted(terms, key=len, reverse=True):
        if len(t) < 2:
            continue
        idx = low_clean.find(t)
        if idx != -1:
            best_pos = idx
            break

    if best_pos == -1:
        # Map character positions roughly via sliding window on normalized text
        norm_clean = normalize_text(clean)
        for t in sorted(terms, key=len, reverse=True):
            if len(t) < 2:
                continue
            nidx = norm_clean.find(t)
            if nidx != -1 and len(norm_clean) > 0:
                best_pos = int((nidx / len(norm_clean)) * len(clean))
                break

    if best_pos == -1:
        return clean[:max_len].rstrip() + "..."

    half = max_len // 2
    start = max(0, best_pos - half)
    end = min(len(clean), start + max_len)
    if end - start < max_len:
        start = max(0, end - max_len)

    # Align to word boundaries
    if start > 0:
        sp = clean.find(" ", start)
        if sp != -1 and sp < best_pos:
            start = sp + 1
    if end < len(clean):
        sp = clean.rfind(" ", start, end)
        if sp != -1 and sp > start + 60:
            end = sp

    prefix = "..." if start > 0 else ""
    suffix = "..." if end < len(clean) else ""
    return f"{prefix}{clean[start:end].strip()}{suffix}"


def _contains_term(norm_blob: str, term: str) -> bool:
    if not norm_blob or not term:
        return False
    return term in norm_blob


def _chunked_in_query(
    conn: sqlite3.Connection,
    sql_template: str,
    ids: list[int],
    chunk_size: int = 400,
) -> list[sqlite3.Row]:
    """Execute a SQL query with an IN ({placeholders}) slot safely in chunks."""
    out: list[sqlite3.Row] = []
    for i in range(0, len(ids), chunk_size):
        chunk = ids[i : i + chunk_size]
        if not chunk:
            continue
        placeholders = ",".join("?" for _ in chunk)
        out.extend(conn.execute(sql_template.format(placeholders=placeholders), chunk).fetchall())
    return out


def _get_fts_candidates(
    conn: sqlite3.Connection,
    concepts: list[set[str]],
    limit: int = 400,
) -> dict[int, float]:
    """Retrieve FTS5 candidate IDs and normalized bonus scores."""
    fts_bonus: dict[int, float] = {}
    all_expanded: set[str] = set()
    for c in concepts:
        all_expanded.update(c)
    if not all_expanded:
        return fts_bonus
    safe_fts = [re.sub(r'["\'()*:]', "", t) for t in all_expanded if len(t) >= 2]
    if not safe_fts:
        return fts_bonus
    expr = " OR ".join(f'"{t}"*' for t in safe_fts[:24])
    try:
        fts_rows = conn.execute(
            "SELECT rowid, bm25(items_fts) AS rank FROM items_fts WHERE items_fts MATCH ? ORDER BY rank ASC LIMIT ?",
            (expr, limit),
        ).fetchall()
        for fr in fts_rows:
            fts_bonus[int(fr["rowid"])] = max(0.5, 4.0 - abs(float(fr["rank"])) * 0.1)
    except sqlite3.OperationalError:
        pass
    return fts_bonus


def deep_search(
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
    limit: int = 25,
) -> dict[str, Any]:
    """Deep Arabic/English multi-field search with synonym expansion and contextual snippets."""
    primary_terms, concepts = extract_query_terms(query)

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

    # Pre-build FTS5 candidates so large archives avoid scanning every row into memory
    fts_bonus: dict[int, float] = _get_fts_candidates(conn, concepts, limit=400) if concepts else {}

    scoped_count = conn.execute(
        f"SELECT COUNT(*) FROM items i {joins} {where_sql}",
        params,
    ).fetchone()[0]

    rows: list[sqlite3.Row] = []
    if concepts and scoped_count > 500 and fts_bonus:
        cand_ids = list(fts_bonus.keys())
        base_cond = f"AND {' AND '.join(where)}" if where else ""
        for i in range(0, len(cand_ids), 400):
            chunk = cand_ids[i : i + 400]
            ph = ",".join("?" for _ in chunk)
            rows.extend(
                conn.execute(
                    f"SELECT i.* FROM items i {joins} WHERE i.id IN ({ph}) {base_cond} ORDER BY i.id ASC",
                    (*chunk, *params),
                ).fetchall()
            )
    if not rows:
        rows = conn.execute(
            f"SELECT i.* FROM items i {joins} {where_sql} ORDER BY i.id ASC",
            params,
        ).fetchall()

    if not rows:
        return {"items": [], "entities": [], "terms": primary_terms}

    item_ids = [r["id"] for r in rows]

    ent_rows = _chunked_in_query(
        conn,
        """
        SELECT e.*, i.url AS source_url, i.platform AS source_platform,
               i.owner_name AS source_owner, i.owner_username AS source_username,
               i.summary AS source_summary
        FROM extracted_entities e
        JOIN items i ON i.id = e.item_id
        WHERE e.item_id IN ({placeholders})
        ORDER BY e.id ASC
        """,
        item_ids,
    )

    ent_by_item: dict[int, list[dict[str, Any]]] = {}
    for er in ent_rows:
        ent_by_item.setdefault(er["item_id"], []).append(dict(er))

    col_rows = _chunked_in_query(
        conn,
        """
        SELECT ci.item_id, c.id AS collection_id, c.name, c.color
        FROM collection_items ci
        JOIN collections c ON c.id = ci.collection_id
        WHERE ci.item_id IN ({placeholders})
        """,
        item_ids,
    )
    col_by_item: dict[int, list[dict[str, Any]]] = {}
    for cr in col_rows:
        col_by_item.setdefault(cr["item_id"], []).append(
            {"id": cr["collection_id"], "name": cr["name"], "color": cr["color"]}
        )

    scored_items: list[tuple[float, dict[str, Any]]] = []
    for r in rows:
        item = dict(r)
        ents = ent_by_item.get(item["id"], [])
        item["entities"] = ents
        item["collections"] = col_by_item.get(item["id"], [])

        if not concepts:
            item["match_score"] = 1.0
            item["matched_terms"] = []
            item["match_snippet"] = extract_best_snippet(item.get("transcript") or item.get("caption"), set())
            scored_items.append((1.0, item))
            continue

        norm_title = normalize_text(item.get("title"))
        norm_owner = normalize_text(f"{item.get('owner_name', '')} {item.get('owner_username', '')}")
        norm_cat = normalize_text(item.get("category"))
        norm_summary = normalize_text(item.get("summary"))
        norm_caption = normalize_text(item.get("caption"))
        norm_transcript = normalize_text(item.get("transcript"))
        norm_notes = normalize_text(item.get("personal_notes"))
        norm_ents = normalize_text(" ".join(f"{e['name']} {e['subtitle']}" for e in ents))
        full_norm = f"{norm_title} {norm_owner} {norm_summary} {norm_ents} {norm_caption} {norm_transcript} {norm_notes}"

        score = 0.0
        matched_concepts = 0
        matched_words: set[str] = set()

        for pt in primary_terms:
            pt_s = _strip_al(pt)
            if _contains_term(full_norm, pt_s):
                score += 2.0

        for grp in concepts:
            grp_hit = False
            grp_score = 0.0
            for term in grp:
                if _contains_term(norm_summary, term):
                    grp_score = max(grp_score, 5.0)
                    grp_hit = True
                    matched_words.add(term)
                if _contains_term(norm_ents, term):
                    grp_score = max(grp_score, 5.0)
                    grp_hit = True
                    matched_words.add(term)
                if _contains_term(norm_title, term) or _contains_term(norm_owner, term):
                    grp_score = max(grp_score, 4.0)
                    grp_hit = True
                    matched_words.add(term)
                if _contains_term(norm_cat, term):
                    grp_score = max(grp_score, 3.5)
                    grp_hit = True
                    matched_words.add(term)
                if _contains_term(norm_notes, term):
                    grp_score = max(grp_score, 4.5)
                    grp_hit = True
                    matched_words.add(term)
                if _contains_term(norm_caption, term):
                    grp_score = max(grp_score, 3.0)
                    grp_hit = True
                    matched_words.add(term)
                if _contains_term(norm_transcript, term):
                    grp_score = max(grp_score, 3.5)
                    grp_hit = True
                    matched_words.add(term)
            if grp_hit:
                matched_concepts += 1
                score += grp_score

        if matched_concepts == 0:
            continue

        # Strong boost when item satisfies ALL or MOST query concepts (AND-like precision)
        coverage = matched_concepts / len(concepts)
        score += coverage * 10.0 + (matched_concepts * 2.5) + fts_bonus.get(item["id"], 0.0)
        if item.get("favorite"):
            score += 0.5

        snippet_source = item.get("transcript") or item.get("caption") or item.get("summary") or ""
        item["match_score"] = round(score, 2)
        item["matched_terms"] = sorted(matched_words)[:8]
        item["match_snippet"] = extract_best_snippet(snippet_source, matched_words)
        scored_items.append((score, item))

    scored_items.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    top_items = [it for _, it in scored_items[:limit]]

    # Score matching extracted entities too (scoped by platform via item_ids)
    scored_entities: list[tuple[float, dict[str, Any]]] = []
    for er in ent_rows:
        ent = dict(er)
        if not concepts:
            scored_entities.append((1.0, ent))
            continue
        blob = normalize_text(f"{ent['name']} {ent['subtitle']} {ent['location_or_url']}")
        hits = sum(1 for grp in concepts if any(_contains_term(blob, t) for t in grp))
        if hits > 0:
            scored_entities.append((float(hits), ent))
    scored_entities.sort(key=lambda pair: (-pair[0], pair[1]["id"]))

    return {
        "items": top_items,
        "entities": [e for _, e in scored_entities[:15]],
        "terms": primary_terms,
        "total_matched": len(scored_items),
    }
