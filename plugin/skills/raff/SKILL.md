---
name: raff
description: |
  Query, search deeply, organize, summarize, build watch plans, and manage the user's offline Raff (رفّ المحفوظات) archive of saved Instagram, Facebook, YouTube, and Music items — using either the Raff MCP server or the local `raff.py` CLI with zero extra API cost.
---

# Raff Universal Agent Skill (رفّ المحفوظات)

Use this skill whenever the user asks about their saved social media posts, Reels, YouTube videos, saved places/restaurants, extracted GitHub tools, To-Do tasks, watch plans, or offline notes. Because Raff exposes the user's local archive via **MCP** and **CLI**, you answer directly using your active agent's quota/model with **zero extra API keys** and **100% offline privacy**.

## Option A: MCP Server (Recommended)

Run the one-command installer (`install.ps1` on Windows or `install.sh` on macOS/Linux) from the Raff repository — it automatically wires **Claude Code**, **OpenAI Codex CLI**, **Google Antigravity**, and **OpenCode**.

Manual setup snippets:

- **Claude Code:**
```bash
claude mcp add raff -- "<RAFF_DIR>/.venv/Scripts/python.exe" "<RAFF_DIR>/skill/mcp_server.py"
```
- **OpenAI Codex CLI:**
```bash
codex mcp add raff -- "<RAFF_DIR>/.venv/Scripts/python.exe" "<RAFF_DIR>/skill/mcp_server.py"
```
- **Claude Desktop / Cursor / Antigravity (`mcp_config.json`):**
```json
{
  "mcpServers": {
    "raff": {
      "command": "<RAFF_DIR>/.venv/Scripts/python.exe",
      "args": ["<RAFF_DIR>/skill/mcp_server.py"]
    }
  }
}
```
- **OpenCode (`~/.config/opencode/opencode.json`):**
```json
{
  "mcp": {
    "raff": {
      "type": "local",
      "command": ["<RAFF_DIR>/.venv/Scripts/python.exe", "<RAFF_DIR>/skill/mcp_server.py"],
      "enabled": true
    }
  }
}
```

### Available MCP Tools
- `get_topic_brief(topic, platform="all", limit=8)` — **Best for detailed Q&A**: returns full transcripts, captions, summaries, notes, and extracted places/tools so you can synthesize a deep, detailed answer.
- `search_vault(query, platform="all", category="all", limit=15)` — Deep Arabic/English synonym-aware search with contextual transcript snippets.
- `get_item(item_id)` — Full metadata, caption, transcript, and entities for one item.
- `vault_stats(platform="all")` / `list_categories(platform="all")` — Stats globally or per platform.
- `list_places_and_tools(entity_type="all", completed=None, platform="all")` — Extracted restaurants/places (with Google Maps links) and AI/coding tools.
- `build_watch_plan_tool(minutes=15, category="all", platform="all")` — Time-boxed watch queue.
- `add_note(item_id, note)` / `mark_item_status(item_id, watched, favorite, highlighted, highlight_text)` — Update notes, status, and pinned quotes.
- `list_todos(bucket="all", done=None)` / `add_todo(title, bucket, item_id, url, ref_label)` / `toggle_todo(todo_id, done)` — Manage the user's Raff To-Do folder.
- `export_markdown()` — Generate an Obsidian/Notion checklist backup.

## Option B: Zero-Dependency CLI (`raff.py`)

```bash
python raff.py stats
python raff.py search "فطار دهب" --limit 10
python raff.py show 5
python raff.py entities --type place
python raff.py plan --minutes 15
python raff.py import path/to/export.zip
```

## Guidelines for Coding Agents
1. **Call `get_topic_brief` first** when the user asks detailed questions ("what did that video say about X?", "best breakfast spots in Dahab") so you read the full transcripts and extracted entities rather than guessing from titles.
2. **Cite real archive records**: Always include the item ID (`#5`), creator username, original URL, and Google Maps link when applicable.
3. **Respect unavailable items**: Items with `status == "unavailable"` must be reported as `"تعذّر الوصول للمحتوى"` without guessing.
