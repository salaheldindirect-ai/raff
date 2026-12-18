#!/usr/bin/env python3
"""Lightweight stdio MCP Server for Raff (رفّ المحفوظات).

Allows ANY MCP-compatible agent (Claude Code, Claude Desktop, OpenAI Codex CLI, Google Antigravity,
OpenCode, Cursor) to search deeply, retrieve full topic briefs with transcripts, plan watch queues,
and manage the user's offline Raff database using the agent's existing model with zero extra API cost.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

try:
    from mcp.server.mcpserver import MCPServer
except ImportError:
    from mcp.server.fastmcp import FastMCP as MCPServer

from backend.database import (
    build_watch_plan,
    create_todo as db_create_todo,
    get_connection,
    get_item as db_get_item,
    get_stats,
    init_db,
    list_entities,
    list_todos as db_list_todos,
    update_item,
    update_todo as db_update_todo,
)
from backend.exporters import export_markdown as db_export_markdown
from backend.search_engine import deep_search

init_db()
mcp = MCPServer("raff")


@mcp.tool()
def search_vault(
    query: str,
    platform: str = "all",
    category: str = "all",
    limit: int = 15,
) -> list[dict]:
    """Deep Arabic/English search (synonyms + stopword-aware) across summaries, transcripts, captions, notes, and extracted entities."""
    conn = get_connection()
    try:
        res = deep_search(
            conn,
            query,
            platform=None if platform == "all" else platform,
            category=None if category == "all" else category,
            limit=limit,
        )
        return [
            {
                "id": it["id"],
                "platform": it["platform"],
                "type": it["item_type"],
                "owner": it["owner_name"] or it["owner_username"],
                "category": it["category"],
                "summary": it["summary"],
                "match_snippet": it.get("match_snippet", ""),
                "match_score": it.get("match_score", 0),
                "entities": [
                    {"type": e["entity_type"], "name": e["name"], "url": e.get("maps_url") or e.get("location_or_url")}
                    for e in (it.get("entities") or [])
                ],
                "watched": bool(it["watched"]),
                "saved_at": it["saved_at"],
                "url": it["url"],
                "local_media_path": it["local_media_path"],
            }
            for it in res["items"]
        ]
    finally:
        conn.close()


@mcp.tool()
def get_topic_brief(topic: str, platform: str = "all", limit: int = 8) -> dict:
    """Return full transcripts, captions, summaries, notes, and extracted Places/Tools for a topic so the active agent can synthesize a detailed answer."""
    conn = get_connection()
    try:
        res = deep_search(
            conn,
            topic,
            platform=None if platform == "all" else platform,
            limit=limit,
        )
        return {
            "topic": topic,
            "platform": platform,
            "total_matched": res.get("total_matched", len(res["items"])),
            "items": [
                {
                    "id": it["id"],
                    "platform": it["platform"],
                    "owner": it["owner_name"] or it["owner_username"],
                    "category": it["category"],
                    "url": it["url"],
                    "summary": it["summary"],
                    "caption": it.get("caption", ""),
                    "transcript": it.get("transcript", ""),
                    "personal_notes": it.get("personal_notes", ""),
                    "entities": it.get("entities", []),
                }
                for it in res["items"]
            ],
            "matching_entities": res["entities"],
        }
    finally:
        conn.close()


@mcp.tool()
def get_item(item_id: int) -> dict:
    """Get full details for a single saved item including full caption, transcript, notes, and extracted entities."""
    conn = get_connection()
    try:
        item = db_get_item(conn, item_id)
        return item or {"error": f"Item {item_id} not found"}
    finally:
        conn.close()


@mcp.tool()
def vault_stats(platform: str = "all") -> dict:
    """Return Raff archive statistics (globally or scoped to a specific platform: instagram, facebook, youtube, music)."""
    conn = get_connection()
    try:
        return get_stats(conn, platform=None if platform == "all" else platform)
    finally:
        conn.close()


@mcp.tool()
def list_categories(platform: str = "all") -> list[dict]:
    """List thematic categories along with item counts (globally or per platform)."""
    conn = get_connection()
    try:
        return get_stats(conn, platform=None if platform == "all" else platform)["categories"]
    finally:
        conn.close()


@mcp.tool()
def build_watch_plan_tool(minutes: int = 15, category: str = "all", platform: str = "all") -> dict:
    """Generate a focused watch queue fitting the user's available time budget (minutes)."""
    conn = get_connection()
    try:
        return build_watch_plan(
            conn,
            minutes=minutes,
            category=None if category == "all" else category,
            platform=None if platform == "all" else platform,
        )
    finally:
        conn.close()


@mcp.tool()
def list_places_and_tools(entity_type: str = "all", completed: int | None = None, platform: str = "all") -> list[dict]:
    """List extracted places (with Google Maps links) and tech tools/GitHub repos from saved videos."""
    conn = get_connection()
    try:
        return list_entities(
            conn,
            entity_type=None if entity_type == "all" else entity_type,
            completed=completed,
            platform=None if platform == "all" else platform,
        )
    finally:
        conn.close()


@mcp.tool()
def add_note(item_id: int, note: str) -> dict:
    """Attach or update personal notes on a saved item."""
    conn = get_connection()
    try:
        updated = update_item(conn, item_id, {"personal_notes": note})
        conn.commit()
        return updated or {"error": f"Item {item_id} not found"}
    finally:
        conn.close()


@mcp.tool()
def mark_item_status(
    item_id: int,
    watched: bool | None = None,
    favorite: bool | None = None,
    highlighted: bool | None = None,
    highlight_text: str | None = None,
) -> dict:
    """Mark a saved item as watched/unwatched, favorite/unfavorite, or pin a highlight quote."""
    payload: dict = {}
    if watched is not None:
        payload["watched"] = int(watched)
    if favorite is not None:
        payload["favorite"] = int(favorite)
    if highlighted is not None:
        payload["highlighted"] = int(highlighted)
    if highlight_text is not None:
        payload["highlight_text"] = highlight_text
    conn = get_connection()
    try:
        updated = update_item(conn, item_id, payload)
        conn.commit()
        return updated or {"error": f"Item {item_id} not found"}
    finally:
        conn.close()


@mcp.tool()
def list_todos(bucket: str = "all", done: int | None = None) -> list[dict]:
    """List items in the user's Raff To-Do folder (buckets: all, places, tools, watch)."""
    conn = get_connection()
    try:
        return db_list_todos(conn, bucket=None if bucket == "all" else bucket, done=done)
    finally:
        conn.close()


@mcp.tool()
def add_todo(
    title: str,
    bucket: str = "watch",
    item_id: int | None = None,
    url: str = "",
    ref_label: str = "",
) -> dict:
    """Add a task to the user's Raff To-Do folder (bucket: places, tools, or watch)."""
    conn = get_connection()
    try:
        created = db_create_todo(
            conn,
            title=title,
            bucket=bucket,
            item_id=item_id,
            url=url,
            ref_label=ref_label,
        )
        conn.commit()
        return created
    finally:
        conn.close()


@mcp.tool()
def toggle_todo(todo_id: int, done: bool) -> dict:
    """Mark a Raff To-Do task as done or open."""
    conn = get_connection()
    try:
        updated = db_update_todo(conn, todo_id, {"done": done})
        conn.commit()
        return updated or {"error": f"Todo {todo_id} not found"}
    finally:
        conn.close()


@mcp.tool()
def export_markdown() -> str:
    """Export the entire Raff library, To-Do queue, and extracted Places/Tools checklists to Obsidian/Notion Markdown."""
    conn = get_connection()
    try:
        return db_export_markdown(conn)
    finally:
        conn.close()


if __name__ == "__main__":
    mcp.run(transport="stdio")
