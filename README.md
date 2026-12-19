# Raff — رفّ المحفوظات

> **Offline-first archive box & local MCP server** for your saved Instagram Reels, Facebook saves, YouTube playlists, Saved Music, and custom folders — with deep Arabic/English transcript search, auto-generated paper sub-folders (Places on Google Maps, Tools & GitHub, Smart Watch Planner), built-in To-Do queue, and **one-command MCP auto-wiring for Claude Code, OpenAI Codex CLI, Claude Desktop, Google Antigravity, and OpenCode**.

![Raff Archive Box Preview](docs/raff-preview.png)

---

## Why Raff?

- **Calm Architectural Archive Box UI:** Every platform sits cleanly in its own tactile kraft folder inside one walnut box — zero sidebar clutter, zero emojis, bundled offline fonts (`Noto Kufi Arabic` + `Noto Sans Arabic`), and 3 curated themes (`Linen & Brown`, `Espresso Dark`, `Sage & Off-White`) with instant `AR ↔ EN` (`RTL ↔ LTR`) switching.
- **Strict Platform Isolation:** Instagram, Facebook, YouTube, Music, and custom collections never leak into each other.
- **Auto-Generated Paper Sub-Folders:** Inside any folder, Raff automatically inspects that folder's contents and generates only the sub-folders that exist inside it:
  - **Places & Maps** (restaurants, cafes, spots with direct Google Maps links)
  - **Tools & GitHub** (AI tools, frameworks, open-source repos)
  - **Watch Plan** (time-boxed 15 / 30 / 60-minute unwatched queues)
  - Empty or irrelevant sub-folders never appear.
- **Deep Bilingual Search (`Ctrl+K`):** Arabic normalization, stopword removal, and Arabic/English synonym expansion across summaries, audio transcripts, captions, notes, and extracted entities.
- **Zero-Cost AI Agent Integration (MCP + Skill):** Connect **Claude Code**, **OpenAI Codex CLI**, **Claude Desktop**, **Google Antigravity**, or **OpenCode** directly to your local SQLite archive over local `stdio` — zero API keys and zero cloud uploads.

---

## Quick Start

### Option 1: Instant Web & Mobile App (PWA — Zero Install)

Open **[https://salaheldindirect-ai.github.io/raff/](https://salaheldindirect-ai.github.io/raff/)** directly in Chrome, Safari, or Edge on your phone or laptop:
- **100% private in-browser IndexedDB vault** — zero accounts, zero servers, zero tracking, works offline after first visit.
- **Direct archive import** — drop Instagram/Facebook ZIPs (parses only saved items safely in-browser via `DecompressionStream`), JSON, HTML, YouTube Takeout CSV, or paste links.
- **Android Share-to-Raff** — install to your home screen and share Reels/links straight into Raff.
- **1-Tap AI Handoff** — send any saved card's full context directly to **ChatGPT**, **Claude**, **Gemini**, or Copy/Share.
- **Sync with Desktop** — export/import `raff-backup.json` seamlessly between the Web PWA and the local Python/MCP desktop app.

### Option 2: Desktop Local Server & MCP (Claude Code / Codex / Ollama)

#### Windows (PowerShell)
```powershell
git clone https://github.com/salaheldindirect-ai/raff.git
cd raff
.\install.ps1
.\run.bat
```

#### macOS / Linux
```bash
git clone https://github.com/salaheldindirect-ai/raff.git
cd raff
chmod +x install.sh run.sh
./install.sh
./run.sh
```

Then open **http://127.0.0.1:8000** in your browser.

*(Want to try it immediately with safe sample data? Run `python raff.py import sample_data/demo_export.json`.)*
*(Optional offline video downloading & Whisper audio transcription: `pip install -r requirements-media.txt`.)*

---

## Connecting to Claude & Codex (MCP)

Running `.\install.ps1` (or `./install.sh`) **automatically installs the universal Raff Skill and registers the local `raff` MCP server** for any detected agent:

| Agent | Automatic Setup by `install.ps1` / `install.sh` |
| --- | --- |
| **Claude Code** | Installs `~/.claude/skills/raff/SKILL.md` and runs `claude mcp add --scope user raff -- ...` |
| **OpenAI Codex CLI** | Installs `~/.agents/skills/raff/SKILL.md` and runs `codex mcp add raff -- ...` |
| **Google Antigravity** | Installs `~/.gemini/config/plugins/raff/` (`plugin.json`, `mcp_config.json`, `SKILL.md`) |
| **OpenCode** | Registers `mcp.raff` inside `~/.config/opencode/opencode.json` (with `.bak` backup) |

### Manual Snippets (Claude Desktop / Cursor)
Add to `claude_desktop_config.json` (Windows: `%APPDATA%\Claude\claude_desktop_config.json`, macOS: `~/Library/Application Support/Claude/claude_desktop_config.json`) or `.cursor/mcp.json`:

```json
{
  "mcpServers": {
    "raff": {
      "command": "C:\\path\\to\\raff\\.venv\\Scripts\\python.exe",
      "args": ["C:\\path\\to\\raff\\skill\\mcp_server.py"]
    }
  }
}
```

Once connected, simply ask Claude or Codex naturally:
- *"Search my Raff archive for saved cafes and spots with Google Maps links"*
- *"List the motion graphics tools I saved and add the top 3 to my To-Do folder"*
- *"Build a 15-minute watch plan from my unwatched AI reels"*

---

## Security & Privacy

Raff is **local-first** — your archive, database, full-text search, and UI stay 100% offline on your machine:
- Binds strictly to **`127.0.0.1:8000`** (never exposed to LAN or internet by default).
- Zero telemetry, zero external CDNs, zero Raff cloud accounts.
- Optional AI CLI agent queries (`claude`, `codex`, `gemini`) run strictly in **read-only mode** with `<untrusted_saved_content>` prompt-injection isolation and copyable install commands (no auto-executed shell commands). Local Ollama keeps queries 100% offline.
- Built-in defenses against XSS, unsafe URL schemes (`http`/`https` only), SQL injection, Path Traversal, oversized uploads (`100 MB` limit), and Zip Bombs (`250 MB` uncompressed / `5,000` entries guard).
- See [SECURITY.md](SECURITY.md) for the full threat model.

---

## Project Structure

```text
raff/
├── raff.py                 # Unified CLI & local server launcher
├── backend/                # FastAPI server, SQLite + FTS5 DB, bilingual search, exporters
├── bridge/                 # Read-only AI assistant bridge (Search, Agent CLI, Ollama)
├── frontend/               # Offline HTML/CSS/JS Archive Box UI + local Arabic fonts
├── ingestion/              # Instagram, Facebook, YouTube, PDF, Markdown & URL parsers
├── pipeline/               # Optional lazy offline video download & Whisper transcription queue
├── plugin/                 # Antigravity plugin manifest & icon
├── skill/                  # Stdio MCP server (13 tools) + universal SKILL.md
├── sample_data/            # Safe fictional demo export for quick testing
├── requirements.txt        # Lightweight core dependencies
├── requirements-media.txt  # Optional yt-dlp + faster-whisper + ffmpeg dependencies
├── install.ps1             # Windows one-command installer & MCP auto-wirer
├── install.sh              # macOS/Linux one-command installer & MCP auto-wirer
├── SECURITY.md             # Security & privacy guarantees
└── LICENSE                 # MIT License
```

---

## License

MIT — see [LICENSE](LICENSE).
