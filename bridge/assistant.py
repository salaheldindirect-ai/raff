"""3-mode Local AI Assistant Bridge for Raff:
1. Local Agent Bridge (pipes grounded vault context to installed `claude`, `codex`, `opencode`, or `gemini` CLI).
2. Ollama Local Mode (calls http://localhost:11434/api/chat offline).
3. Deep Local Search Fallback (Arabic/English synonym-aware multi-field search with detailed transcript snippets).
"""

from __future__ import annotations

import os
import shutil
import sqlite3
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import requests

from backend.config import detect_available_clis, load_settings
from backend.database import get_item, get_stats, list_items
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


def _candidate_clis(requested: str) -> list[str]:
    ordered: list[str] = []
    if requested and requested not in ("auto", "ollama", "search"):
        if shutil.which(requested):
            ordered.append(requested)
        return ordered
    for candidate in CLI_PRIORITY:
        if shutil.which(candidate) and candidate not in ordered:
            ordered.append(candidate)
    return ordered


def _call_cli_agent(
    agent_cli: str,
    prompt: str,
    *,
    allow_actions: bool = False,
    timeout: int = 120,
) -> tuple[bool, str]:
    exe = shutil.which(agent_cli)
    if not exe:
        return False, f"CLI '{agent_cli}' not found in PATH."

    tmp_out_path: Path | None = None
    use_stdin = False

    if agent_cli == "claude":
        use_stdin = True
        if allow_actions:
            cmd = [
                exe,
                "-p",
                "--permission-mode",
                "acceptEdits",
                "--allowedTools",
                "Bash,WebSearch,WebFetch,Read,Write,Edit",
            ]
        else:
            cmd = [exe, "-p", "--tools", "WebSearch,WebFetch"]
    elif agent_cli == "codex":
        use_stdin = True
        fd, tmp_name = tempfile.mkstemp(prefix="raff_codex_", suffix=".txt")
        os.close(fd)
        tmp_out_path = Path(tmp_name)
        if allow_actions:
            cmd = [
                exe,
                "exec",
                "-s",
                "workspace-write",
                "--approve-for-me",
                "-c",
                "sandbox_workspace_write.network_access=true",
                "--skip-git-repo-check",
                "-o",
                str(tmp_out_path),
                "-",
            ]
        else:
            cmd = [
                exe,
                "exec",
                "-s",
                "read-only",
                "--skip-git-repo-check",
                "-o",
                str(tmp_out_path),
                "-",
            ]
    elif agent_cli == "opencode":
        cmd = [exe, "run", prompt]
    elif agent_cli == "gemini":
        use_stdin = True
        cmd = [exe, "-p", ""]
    else:
        return False, f"Unsupported agent CLI: {agent_cli}"

    try:
        proc = subprocess.run(
            cmd,
            input=prompt if use_stdin else None,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
        out = ""
        if tmp_out_path and tmp_out_path.exists():
            out = tmp_out_path.read_text(encoding="utf-8", errors="replace").strip()
        if not out:
            out = (proc.stdout or "").strip()

        low_out = out.lower()
        if "not logged in" in low_out or "please run /login" in low_out:
            return False, f"{agent_cli}: {out[:160]}"

        if proc.returncode == 0 and out:
            return True, out
        err = (proc.stderr or out or f"Exit code {proc.returncode}")[:240]
        return False, err
    except subprocess.TimeoutExpired:
        return False, f"{agent_cli} timed out after {timeout}s."
    except Exception as exc:
        return False, str(exc)
    finally:
        if tmp_out_path:
            try:
                tmp_out_path.unlink(missing_ok=True)
            except OSError:
                pass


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
        candidates = _candidate_clis(requested_cli)
        errors: list[str] = []
        for cli_name in candidates:
            ok, reply = _call_cli_agent(cli_name, prompt, allow_actions=False, timeout=75)
            if ok:
                return {
                    "mode_used": f"agent:{cli_name}",
                    "answer": reply,
                    "citations": items[:8],
                    "entities": entities[:10],
                    "available_clis": clis,
                    "copyable_agent_prompt": prompt,
                }
            errors.append(f"{cli_name}: {reply}")

        err_detail = (
            " | ".join(errors)
            if errors
            else (
                f"لا يوجد وكيل CLI متاح ({requested_cli})."
                if lang == "ar"
                else f"No CLI agent available ({requested_cli})."
            )
        )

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


def _build_item_context_block(
    item: dict[str, Any],
    question: str,
    *,
    allow_actions: bool = False,
    history: list[dict[str, str]] | None = None,
    lang: str = "ar",
) -> str:
    ents = item.get("entities") or []
    ent_lines = [
        f"- [{e.get('entity_type', 'entity')}] {e.get('name', '')}: {e.get('subtitle', '')} "
        f"({e.get('maps_url') or e.get('location_or_url') or ''})".strip()
        for e in ents
    ]
    author = (
        f"@{item['owner_username']}"
        if item.get("owner_username")
        else (item.get("owner_name") or item.get("platform") or "")
    )
    transcript = (item.get("transcript") or "").strip()[:6000]
    caption = (item.get("caption") or "").strip()[:2500]
    summary = (item.get("summary") or "").strip()
    notes = (item.get("personal_notes") or "").strip()
    quote = (item.get("highlight_text") or "").strip()

    if lang == "en":
        action_rule = (
            "EXECUTION MODE ENABLED: The user explicitly authorized you to run safe local install/download commands "
            "or fetch docs if their request asks to install/download a library or tool. Verify what you did and report exact results."
            if allow_actions
            else "READ-ONLY RESEARCH MODE: Do NOT modify files or run shell installs. Explain the library/tool/topic in detail, "
            "provide direct official GitHub/docs URLs, and include clean copyable install/usage commands in fenced code blocks."
        )
        header = [
            f"You are Raff's focused AI assistant analyzing ONE specific saved item (#{item['id']}) from the user's personal archive.",
            "Identify any library, GitHub repository, AI tool, framework, place, or technique mentioned in the transcript/caption below — "
            "even if only spoken informally or phonetically. Give a thorough, structured, practical answer in English with direct links (https://...) and fenced code blocks. Avoid emojis.",
            action_rule,
        ]
    else:
        action_rule = (
            "وضع التنفيذ والتنزيل مفعّل: المستخدم سمح لك صراحةً بتنفيذ أوامر التثبيت أو التنزيل المطلوبة على جهازه إذا طلب ذلك في رسالته. "
            "تحقّق من نجاح التنفيذ واذكر المسار أو النتيجة بدقة."
            if allow_actions
            else "وضع البحث والإجابة فقط (قراءة فقط): لا تقم بتعديل ملفات أو تنفيذ أوامر تثبيت؛ اشرح المكتبة/الأداة/الموضوع بالتفصيل، "
            "أحضر الرابط الرسمي المباشر (GitHub أو الموقع الرسمي بصيغة https://...)، واكتب أوامر التثبيت والاستخدام الجاهزة داخل code blocks."
        )
        header = [
            f"أنت المساعد الذكي داخل كارت محفوظة واحدة (#{item['id']}) في تطبيق رفّ (Raff).",
            "مهمتك فهم هذا الفيديو/المنشور بعمق اعتماداً على التفريغ الصوتي والكابشن والملخص أدناه، وتحديد اسم أي مكتبة أو أداة أو مشروع GitHub أو مكان يُذكر فيها حتى لو نُطق بالعربية أو بشكل غير حرفي، "
            "وشرحه بالتفصيل بالعربية بشكل منظم مع الروابط الرسمية المباشرة (https://...) وأوامر التثبيت والاستخدام العملية، وبدون استخدام إيموجي.",
            action_rule,
        ]

    record_lines = [
        "\n--- Saved Item Record ---",
        f"ID: #{item['id']}",
        f"Platform / Type: {item.get('platform')} · {item.get('item_type')} · {item.get('category')}",
        f"Creator: {author}",
        f"Title: {item.get('title') or ''}",
        f"Original URL: {item.get('url') or ''}",
    ]
    if summary:
        record_lines.append(f"Summary:\n{summary}")
    if caption:
        record_lines.append(f"Caption:\n{caption}")
    if transcript:
        record_lines.append(f"Audio Transcript:\n{transcript}")
    if quote:
        record_lines.append(f"User Pinned Quote:\n{quote}")
    if notes:
        record_lines.append(f"User Personal Notes:\n{notes}")
    if ent_lines:
        record_lines.append("Extracted Places & Tools:\n" + "\n".join(ent_lines))

    conv_lines: list[str] = []
    if history:
        conv_lines.append("\n--- Previous Turns On This Card ---")
        for turn in history[-6:]:
            role = "User" if turn.get("role") == "user" else "Assistant"
            text = (turn.get("content") or "").strip()[:1200]
            if text:
                conv_lines.append(f"{role}: {text}")

    q_label = "\nUser's Current Request:" if lang == "en" else "\nطلب المستخدم الحالي حول هذا الفيديو:"
    return "\n".join(header + record_lines + conv_lines + [q_label, question.strip()])


def _format_local_item_fallback(
    item: dict[str, Any],
    question: str,
    note: str,
    lang: str = "ar",
) -> str:
    ents = item.get("entities") or []
    lines = [note, ""]
    if lang == "en":
        lines.append(f"**Local snapshot for item #{item['id']}** (for your question: «{question}»):")
        if item.get("summary"):
            lines.append(f"- **Summary:** {item['summary']}")
        if ents:
            lines.append("- **Extracted Tools / Places:**")
            for e in ents:
                ref = e.get("maps_url") or e.get("location_or_url") or ""
                lines.append(f"  - **{e['name']}** — {e.get('subtitle', '')} {ref}".strip())
        if item.get("url"):
            lines.append(f"- **Original URL:** {item['url']}")
        lines.append("\nTip: Sign in to `claude` (`claude /login`) or `codex`, or start local Ollama, to get full live AI research & execution right inside this card.")
    else:
        lines.append(f"**ملخص محلي للعنصر #{item['id']}** (بخصوص سؤالك: «{question}»):")
        if item.get("summary"):
            lines.append(f"- **الملخص:** {item['summary']}")
        if ents:
            lines.append("- **الأدوات والأماكن المستخرجة منه:**")
            for e in ents:
                ref = e.get("maps_url") or e.get("location_or_url") or ""
                lines.append(f"  - **{e['name']}** — {e.get('subtitle', '')} {ref}".strip())
        if item.get("url"):
            lines.append(f"- **الرابط الأصلي:** {item['url']}")
        lines.append("\nملاحظة: شغّل تسجيل الدخول في `claude` أو `codex` (أو Ollama محلياً) للحصول على بحث وتفصيل وتنزيل مباشر من داخل الكارت.")
    return "\n".join(lines)


def ask_about_item(
    conn: sqlite3.Connection,
    item_id: int,
    question: str,
    *,
    agent_override: str | None = None,
    allow_actions: bool = False,
    history: list[dict[str, str]] | None = None,
    lang: str = "ar",
) -> dict[str, Any]:
    item = get_item(conn, item_id)
    if not item:
        raise ValueError(f"Item #{item_id} not found")

    settings = load_settings()
    clis = detect_available_clis()
    prompt = _build_item_context_block(
        item,
        question,
        allow_actions=allow_actions,
        history=history,
        lang=lang,
    )

    choice = (agent_override or "auto").strip().lower()
    errors: list[str] = []

    if choice == "ollama":
        ollama_url = settings.get("ollama_url", "http://localhost:11434")
        ollama_model = settings.get("ollama_model", "llama3.1:8b")
        ok, reply = _call_ollama(ollama_url, ollama_model, prompt, lang=lang)
        if ok:
            return {
                "item_id": item_id,
                "mode_used": f"ollama:{ollama_model}",
                "allow_actions": False,
                "answer": reply,
                "available_clis": clis,
                "copyable_agent_prompt": prompt,
            }
        errors.append(f"ollama: {reply}")
    else:
        # Build candidate CLI order: explicit choice first, or settings preference + all installed CLIs
        if choice != "auto":
            candidates = _candidate_clis(choice)
        else:
            pref = settings.get("agent_cli", "auto")
            candidates = []
            if pref and pref != "auto" and shutil.which(pref):
                candidates.append(pref)
            for c in _candidate_clis("auto"):
                if c not in candidates:
                    candidates.append(c)

        for cli_name in candidates:
            ok, reply = _call_cli_agent(
                cli_name,
                prompt,
                allow_actions=allow_actions,
                timeout=150 if allow_actions else 110,
            )
            if ok:
                return {
                    "item_id": item_id,
                    "mode_used": f"agent:{cli_name}",
                    "allow_actions": allow_actions,
                    "answer": reply,
                    "available_clis": clis,
                    "copyable_agent_prompt": prompt,
                }
            errors.append(f"{cli_name}: {reply}")

        # If auto mode and no CLI succeeded, try local Ollama if reachable
        if choice == "auto" and clis.get("ollama"):
            ollama_url = settings.get("ollama_url", "http://localhost:11434")
            ollama_model = settings.get("ollama_model", "llama3.1:8b")
            ok, reply = _call_ollama(ollama_url, ollama_model, prompt, lang=lang)
            if ok:
                return {
                    "item_id": item_id,
                    "mode_used": f"ollama:{ollama_model}",
                    "allow_actions": False,
                    "answer": reply,
                    "available_clis": clis,
                    "copyable_agent_prompt": prompt,
                }
            errors.append(f"ollama: {reply}")

    err_summary = " | ".join(errors) if errors else (
        "لا يوجد وكيل ذكاء اصطناعي متصل حالياً." if lang == "ar" else "No local AI CLI or Ollama server available."
    )
    fallback_note = (
        f"تعذّر الاتصال بالوكيل المحلي ({err_summary})"
        if lang == "ar"
        else f"Could not reach local AI agent ({err_summary})"
    )
    return {
        "item_id": item_id,
        "mode_used": "local_fallback",
        "allow_actions": False,
        "answer": _format_local_item_fallback(item, question, fallback_note, lang=lang),
        "available_clis": clis,
        "copyable_agent_prompt": prompt,
    }
