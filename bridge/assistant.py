"""3-mode Local AI Assistant Bridge for Raff:
1. Local Agent Bridge (pipes grounded vault context to installed `claude`, `codex`, `opencode`, or `gemini` CLI).
2. Ollama Local Mode (calls http://localhost:11434/api/chat offline).
3. Deep Local Search Fallback (Arabic/English synonym-aware multi-field search with detailed transcript snippets).
"""

from __future__ import annotations

import shutil
import sqlite3
import subprocess
from typing import Any

import requests

from backend.config import detect_available_clis, load_settings
from backend.database import get_stats, list_items
from backend.search_engine import deep_search

CLI_PRIORITY = ("claude", "codex", "opencode", "gemini")


def _build_context_block(
    question: str,
    items: list[dict[str, Any]],
    entities: list[dict[str, Any]],
    stats: dict[str, Any],
    lang: str = "ar",
) -> str:
    if lang == "en":
        lines = [
            f"You are the personal AI assistant for the user's Raff archive ({stats['total_items']} items in scope).",
            "Answer thoroughly in English using ONLY the retrieved saved items below. Cite item IDs (#id), account names, transcript details, and direct links or Google Maps URLs.",
            f"\nUser Question: {question}\n",
            "--- Retrieved Saved Items ---",
        ]
    else:
        lines = [
            f"أنت المساعد الشخصي الذكي لمكتبة رفّ — Raff ({stats['total_items']} عنصراً في النطاق الحالي).",
            "أجب بالعربية بإسهاب ودقة وتنظيم اعتماداً فقط على العناصر المسترجعة أدناه. اذكر رقم العنصر (#id)، اسم الحساب، التفاصيل الفعلية من التفريغ الصوتي/الكابشن، وأي أدوات أو أماكن مستخرجة بروابطها.",
            f"\nسؤال المستخدم: {question}\n",
            "--- العناصر المسترجعة من قاعدة البيانات ---",
        ]

    for it in items[:10]:
        summary = it.get("summary") or it.get("title") or (it.get("caption") or "")[:220]
        caption = (it.get("caption") or "").strip()[:360]
        transcript = (it.get("transcript") or "").strip()[:750]
        notes = (it.get("personal_notes") or "").strip()
        ents = it.get("entities") or []
        ent_line = ", ".join(
            f"{e['name']} ({e.get('maps_url') or e.get('location_or_url') or e['subtitle']})"
            for e in ents
        )
        lines.append(
            f"[#{it['id']}] ({it['platform']} · {it['item_type']} · {it['category']}) @{it['owner_username'] or it['owner_name']} | {it['url']}\n"
            f"Summary: {summary}\n"
            + (f"Caption: {caption}\n" if caption else "")
            + (f"Transcript: {transcript}\n" if transcript else "")
            + (f"User Notes: {notes}\n" if notes else "")
            + (f"Extracted Places/Tools: {ent_line}\n" if ent_line else "")
        )

    if entities:
        lines.append("--- Matching Places & Tools ---")
        for e in entities[:12]:
            kind = "Place" if e["entity_type"] == "place" else "Tool"
            lines.append(f"- [{kind}] {e['name']}: {e['subtitle']} ({e.get('maps_url') or e.get('location_or_url')})")

    return "\n".join(lines)


def _format_detailed_local_answer(
    question: str,
    items: list[dict[str, Any]],
    entities: list[dict[str, Any]],
    stats: dict[str, Any],
    *,
    lang: str = "ar",
    platform: str = "all",
    note: str = "",
) -> str:
    parts: list[str] = []
    if note:
        parts.append(f"{note}\n")

    if not items and not entities:
        if lang == "en":
            return (
                (parts[0] if parts else "")
                + f"No matching saved items were found for «{question}» within {stats['total_items']} items (platform: {platform}).\n"
                "Try keywords like: Claude, Dahab, breakfast, Vibe Coding, security, design, or switch platform filter to All."
            )
        return (
            (parts[0] if parts else "")
            + f"لم يتم العثور على نتائج مطابقة لـ «{question}» داخل {stats['total_items']} عنصراً في النطاق المحدد ({platform}).\n"
            "جرّب كلمات مفتاحية مثل: Claude، دهب، فطار، المعادي، برمجة، أمان، ألوان، أو بدّل التصفية إلى «الكل»."
        )

    if lang == "en":
        parts.append(
            f"Found **{len(items)}** relevant saved item(s)"
            + (f" and **{len(entities)}** extracted place(s)/tool(s)" if entities else "")
            + f" for «{question}»:\n"
        )
    else:
        parts.append(
            f"تم العثور على **{len(items)}** نتيجة مطابقة بالتفصيل"
            + (f" و**{len(entities)}** مكان/أداة مستخرجة" if entities else "")
            + f" لسؤالك «{question}»:\n"
        )

    for idx, it in enumerate(items[:8], start=1):
        owner = it.get("owner_name") or (f"@{it['owner_username']}" if it.get("owner_username") else it["platform"])
        summary = it.get("summary") or it.get("title") or (it.get("caption") or "")[:200]
        if lang == "en":
            status_tag = "Watched ✓" if it.get("watched") else "Unwatched"
        else:
            status_tag = "تمت المشاهدة ✓" if it.get("watched") else "لم يُشاهد بعد"

        parts.append(f"{idx}. **{owner}** — {it['category']} · {status_tag} (#{it['id']})")
        if summary:
            parts.append(f"   {summary}")

        snippet = (it.get("match_snippet") or "").strip()
        if snippet and snippet != summary:
            label = "Excerpt from transcript/caption" if lang == "en" else "مقتطف من التفريغ/الكابشن"
            parts.append(f"   — {label}: «{snippet}»")

        if it.get("personal_notes"):
            nlabel = "Your note" if lang == "en" else "ملاحظتك"
            parts.append(f"   — {nlabel}: {it['personal_notes']}")

        ents = it.get("entities") or []
        if ents:
            ent_strs = [e["name"] for e in ents[:4]]
            elabel = "Extracted" if lang == "en" else "المستخرج"
            parts.append(f"   {elabel}: " + " · ".join(ent_strs))

    if entities:
        parts.append("\n**" + ("Extracted Places & Tools:" if lang == "en" else "الأماكن والأدوات المستخرجة ذات الصلة:") + "**")
        seen_names: set[str] = set()
        for e in entities[:10]:
            if e["name"] in seen_names:
                continue
            seen_names.add(e["name"])
            kind_lbl = ("Place" if lang == "en" else "مكان") if e["entity_type"] == "place" else ("Tool" if lang == "en" else "أداة")
            ref = e.get("maps_url") or e.get("location_or_url") or ""
            parts.append(f"- [{kind_lbl}] **{e['name']}** — {e['subtitle']}" + (f" ({ref})" if ref else ""))

    return "\n".join(parts)


def _resolve_agent_cli(requested: str) -> str | None:
    if requested and requested != "auto":
        return requested if shutil.which(requested) else None
    for candidate in CLI_PRIORITY:
        if shutil.which(candidate):
            return candidate
    return None


def _call_cli_agent(agent_cli: str, prompt: str) -> tuple[bool, str]:
    exe = shutil.which(agent_cli)
    if not exe:
        return False, f"CLI '{agent_cli}' not found in PATH."
    if agent_cli == "claude":
        cmd = [exe, "-p", prompt]
    elif agent_cli == "codex":
        cmd = [exe, "exec", prompt]
    elif agent_cli == "opencode":
        cmd = [exe, "run", prompt]
    elif agent_cli == "gemini":
        cmd = [exe, "-p", prompt]
    else:
        return False, f"Unsupported agent CLI: {agent_cli}"

    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=55,
            check=False,
        )
        out = (proc.stdout or "").strip()
        if proc.returncode == 0 and out:
            return True, out
        err = (proc.stderr or out or f"Exit code {proc.returncode}")[:240]
        return False, err
    except Exception as exc:
        return False, str(exc)


def _call_ollama(ollama_url: str, model: str, prompt: str, lang: str = "ar") -> tuple[bool, str]:
    endpoint = ollama_url.rstrip("/") + "/api/chat"
    sys_msg = (
        "You are Raff's personal archive assistant. Answer thoroughly in English using ONLY the provided vault records."
        if lang == "en"
        else "أنت مساعد رفّ المحفوظات (Raff). أجب بالعربية بإسهاب ودقة بناءً على البيانات المرفقة فقط."
    )
    try:
        resp = requests.post(
            endpoint,
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": sys_msg},
                    {"role": "user", "content": prompt},
                ],
                "stream": False,
            },
            timeout=50,
        )
        if resp.status_code != 200:
            return False, f"Ollama HTTP {resp.status_code}: {resp.text[:200]}"
        data = resp.json()
        content = ((data.get("message") or {}).get("content") or "").strip()
        if content:
            return True, content
        return False, "Empty response from Ollama."
    except Exception as exc:
        return False, str(exc)


def list_ollama_models(ollama_url: str | None = None) -> dict[str, Any]:
    settings = load_settings()
    base = (ollama_url or settings.get("ollama_url") or "http://localhost:11434").rstrip("/")
    try:
        resp = requests.get(f"{base}/api/tags", timeout=3)
        if resp.status_code == 200:
            models = [m.get("name") for m in (resp.json().get("models") or []) if m.get("name")]
            return {"reachable": True, "models": models}
        return {"reachable": False, "models": [], "error": f"HTTP {resp.status_code}"}
    except Exception as exc:
        return {"reachable": False, "models": [], "error": str(exc)}


def ask_vault(
    conn: sqlite3.Connection,
    question: str,
    *,
    mode_override: str | None = None,
    platform: str | None = None,
    lang: str = "ar",
) -> dict[str, Any]:
    settings = load_settings()
    mode = mode_override or settings.get("ai_mode", "search")
    active_platform = platform if (platform and platform != "all") else None
    stats = get_stats(conn, platform=active_platform)

    res = deep_search(conn, question, platform=active_platform, limit=10)
    items = res["items"]
    entities = res["entities"]

    # Handle broad overview questions when no specific keywords matched
    if not items and any(
        w in question.lower() for w in ("كل", "ملخص", "احصائيات", "إحصائيات", "أهم", "محتوى", "summary", "overview", "all")
    ):
        items = list_items(conn, platform=active_platform, limit=10)["items"]

    prompt = _build_context_block(question, items, entities, stats, lang=lang)
    clis = detect_available_clis()

    if mode == "agent":
        requested_cli = settings.get("agent_cli", "auto")
        resolved_cli = _resolve_agent_cli(requested_cli)
        if resolved_cli:
            ok, reply = _call_cli_agent(resolved_cli, prompt)
            if ok:
                return {
                    "mode_used": f"agent:{resolved_cli}",
                    "answer": reply,
                    "citations": items[:8],
                    "entities": entities[:10],
                    "available_clis": clis,
                    "copyable_agent_prompt": prompt,
                }
            err_detail = reply
        else:
            err_detail = f"لا يوجد وكيل CLI متاح ({requested_cli})." if lang == "ar" else f"No CLI agent available ({requested_cli})."

        fallback_note = (
            f"تعذّر تشغيل الوكيل المحلي ({err_detail}) — تم عرض البحث العميق المحلي."
            if lang == "ar"
            else f"Could not run local CLI agent ({err_detail}) — showing detailed local search instead."
        )
        return {
            "mode_used": "search_fallback",
            "answer": _format_detailed_local_answer(
                question, items, entities, stats, lang=lang, platform=active_platform or "all", note=fallback_note
            ),
            "citations": items[:8],
            "entities": entities[:10],
            "available_clis": clis,
            "copyable_agent_prompt": prompt,
        }

    if mode == "ollama":
        ollama_url = settings.get("ollama_url", "http://localhost:11434")
        ollama_model = settings.get("ollama_model", "llama3.1:8b")
        ok, reply = _call_ollama(ollama_url, ollama_model, prompt, lang=lang)
        if ok:
            return {
                "mode_used": f"ollama:{ollama_model}",
                "answer": reply,
                "citations": items[:8],
                "entities": entities[:10],
                "available_clis": clis,
                "copyable_agent_prompt": prompt,
            }
        fallback_note = (
            f"خادم Ollama غير متاح حالياً ({reply}) — تم عرض البحث العميق المحلي."
            if lang == "ar"
            else f"Ollama server unreachable ({reply}) — showing detailed local search instead."
        )
        return {
            "mode_used": "search_fallback",
            "answer": _format_detailed_local_answer(
                question, items, entities, stats, lang=lang, platform=active_platform or "all", note=fallback_note
            ),
            "citations": items[:8],
            "entities": entities[:10],
            "available_clis": clis,
            "copyable_agent_prompt": prompt,
        }

    return {
        "mode_used": "search",
        "answer": _format_detailed_local_answer(
            question, items, entities, stats, lang=lang, platform=active_platform or "all"
        ),
        "citations": items[:8],
        "entities": entities[:10],
        "available_clis": clis,
        "copyable_agent_prompt": prompt,
    }
