#!/usr/bin/env python3
"""Raff (رفّ المحفوظات) unified CLI & local server launcher."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from backend.config import ensure_dirs
from backend.database import (
    build_watch_plan,
    get_connection,
    get_item,
    get_stats,
    init_db,
    list_entities,
    update_item,
)
from backend.exporters import export_json, export_markdown
from backend.search_engine import deep_search
from bridge.assistant import ask_vault
from ingestion.router import ingest_bytes


def cmd_serve(args: argparse.Namespace) -> None:
    import uvicorn

    ensure_dirs()
    init_db()
    uvicorn.run("backend.app:app", host=args.host, port=args.port, reload=args.reload)


def cmd_import(args: argparse.Namespace) -> None:
    init_db()
    file_path = Path(args.file).expanduser().resolve()
    if not file_path.exists():
        print(f"File not found: {file_path}", file=sys.stderr)
        sys.exit(1)
    progress_path = Path(args.progress).expanduser().resolve() if args.progress else None
    conn = get_connection()
    try:
        res = ingest_bytes(
            conn,
            file_path.name,
            file_path.read_bytes(),
            platform_hint=args.platform,
            progress_path=progress_path,
        )
        print(json.dumps(res, ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_stats(_args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        print(json.dumps(get_stats(conn), ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_search(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        res = deep_search(
            conn,
            args.query,
            platform=None if args.platform == "all" else args.platform,
            category=None if args.category == "all" else args.category,
            limit=args.limit,
        )
        hits = res["items"]
        out = [
            {
                "id": it["id"],
                "platform": it["platform"],
                "owner": it["owner_name"] or it["owner_username"],
                "category": it["category"],
                "summary": it["summary"],
                "url": it["url"],
            }
            for it in hits
        ]
        print(json.dumps(out, ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_show(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        item = get_item(conn, args.item_id)
        if not item:
            print(f"Item {args.item_id} not found", file=sys.stderr)
            sys.exit(1)
        print(json.dumps(item, ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_entities(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        ents = list_entities(
            conn,
            entity_type=None if args.type == "all" else args.type,
            q=args.query,
        )
        print(json.dumps(ents, ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_plan(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        plan = build_watch_plan(
            conn,
            minutes=args.minutes,
            category=None if args.category == "all" else args.category,
            platform=None if args.platform == "all" else args.platform,
        )
        print(json.dumps(plan, ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_ask(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        res = ask_vault(conn, args.question, mode_override=args.mode)
        print(res["answer"])
    finally:
        conn.close()


def cmd_note(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        it = update_item(conn, args.item_id, {"personal_notes": args.text})
        conn.commit()
        print(json.dumps(it, ensure_ascii=False, indent=2))
    finally:
        conn.close()


def cmd_export(args: argparse.Namespace) -> None:
    init_db()
    conn = get_connection()
    try:
        content = export_markdown(conn) if args.format == "markdown" else export_json(conn)
        if args.out:
            out_path = Path(args.out).resolve()
            out_path.write_text(content, encoding="utf-8")
            print(f"Exported {args.format} to {out_path}")
        else:
            print(content)
    finally:
        conn.close()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="raff", description="Raff (رفّ المحفوظات) CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_serve = sub.add_parser("serve", help="Start the local Raff web server")
    p_serve.add_argument("--host", default="127.0.0.1")
    p_serve.add_argument("--port", type=int, default=8000)
    p_serve.add_argument("--reload", action="store_true")
    p_serve.set_defaults(func=cmd_serve)

    p_imp = sub.add_parser("import", help="Import an export file (.zip, .json, .html, .csv, .md, .pdf)")
    p_imp.add_argument("file")
    p_imp.add_argument("--platform", default="auto")
    p_imp.add_argument("--progress", default=None, help="Optional progress.json for enriched transcripts")
    p_imp.set_defaults(func=cmd_import)

    p_stats = sub.add_parser("stats", help="Show Raff archive statistics")
    p_stats.set_defaults(func=cmd_stats)

    p_search = sub.add_parser("search", help="Full-text search across items and transcripts")
    p_search.add_argument("query")
    p_search.add_argument("--platform", default="all")
    p_search.add_argument("--category", default="all")
    p_search.add_argument("--limit", type=int, default=15)
    p_search.set_defaults(func=cmd_search)

    p_show = sub.add_parser("show", help="Show full item details")
    p_show.add_argument("item_id", type=int)
    p_show.set_defaults(func=cmd_show)

    p_ent = sub.add_parser("entities", help="List extracted places and tools")
    p_ent.add_argument("--type", default="all", choices=["all", "place", "tool"])
    p_ent.add_argument("--query", default=None)
    p_ent.set_defaults(func=cmd_entities)

    p_plan = sub.add_parser("plan", help="Generate a time-boxed watch plan")
    p_plan.add_argument("--minutes", type=int, default=15)
    p_plan.add_argument("--category", default="all")
    p_plan.add_argument("--platform", default="all")
    p_plan.set_defaults(func=cmd_plan)

    p_ask = sub.add_parser("ask", help="Ask the local AI assistant / search bridge")
    p_ask.add_argument("question")
    p_ask.add_argument("--mode", default=None, choices=["search", "agent", "ollama"])
    p_ask.set_defaults(func=cmd_ask)

    p_note = sub.add_parser("note", help="Update personal note on an item")
    p_note.add_argument("item_id", type=int)
    p_note.add_argument("text")
    p_note.set_defaults(func=cmd_note)

    p_exp = sub.add_parser("export", help="Export archive to Markdown or JSON")
    p_exp.add_argument("--format", default="markdown", choices=["markdown", "json"])
    p_exp.add_argument("--out", default=None)
    p_exp.set_defaults(func=cmd_export)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
