# Raff — رفّ المحفوظات

> **Offline-first archive box & local MCP server** for your saved Instagram Reels, Facebook saves, YouTube playlists, Saved Music, and custom folders — with deep Arabic/English transcript search, auto-generated paper sub-folders (Places on Google Maps, Tools & GitHub, Smart Watch Planner), an in-card read-only AI Studio, built-in To-Do queue, lossless backup/restore, and **one-command MCP auto-wiring for Claude Code, OpenAI Codex CLI, Claude Desktop, Google Antigravity, and OpenCode**.

![Raff Archive Box Preview](docs/raff-preview.png)

<details>
<summary><strong>نبذة سريعة بالعربية (اضغط للتوسيع)</strong></summary>

**رفّ المحفوظات (Raff)** هو أرشيف محلي بالكامل (100% أوفلاين على جهازك) يجمع كل ما حفظته من **إنستجرام، وفيسبوك، ويوتيوب، والموسيقى المحفوظة، وفولدراتك المخصّصة** داخل واجهة هادئة على شكل **صندوق خشبي وفولدرات ورقية** بدون فوضى أو إعلانات أو حسابات سحابية:

- **عزل كامل للمنصات:** كل منصة داخل فولدرها الخاص بدون أي تسرب بين إنستجرام وفيسبوك ويوتيوب والموسيقى.
- **فولدرات فرعية تلقائية:** بمجرد فتح أي فولدر، يولّد رفّ تلقائياً الفولدرات الفرعية الموجودة فعلياً بداخله فقط (**الأماكن والخرائط** بروابط Google Maps، **الأدوات و GitHub**، **خطة المشاهدة** 15/30/60 دقيقة).
- **بحث عميق ثنائي اللغة (`Ctrl+K`):** يوحّد الحروف العربية، يزيل كلمات الوقف، ويوسّع المرادفات بين العربية والإنجليزية داخل الملخصات والتفريغ الصوتي والكابشن والملاحظات.
- **مساعد AI داخل كارت العنصر (للقراءة فقط):** اسأل **Claude Code** أو **Codex CLI** أو **OpenCode** أو **Gemini CLI** أو **Ollama** المحلي مباشرة عن أي فيديو محفوظ للحصول على شرح وروابط رسمية وأوامر تثبيت قابلة للنسخ — بدون تنفيذ أوامر تلقائياً.
- **ربط MCP مجاني بضغطة واحدة:** يعمل مع **Claude Code** و**OpenAI Codex CLI** و**Claude Desktop** و**Google Antigravity** و**OpenCode** عبر `stdio` المحلي بدون أي مفاتيح API.
- **أمان وخصوصية مشدّدة:** يعمل محلياً على `127.0.0.1:8000` فقط، مع حماية ضد CSRF وDNS Rebinding وSSRF وXSS وZip Slip وZip Bombs، ونسخ احتياطي كامل قابل للاستعادة (`raff-backup.json` و`raff-backup.md`).

</details>

---

## Core Features

| Feature | Details |
| --- | --- |
| **Calm Archive Box UI** | Every platform sits in its own tactile kraft folder inside a single walnut box — zero redundant sidebar, zero emojis, bundled offline fonts (`Noto Kufi Arabic` + `Noto Sans Arabic`), **3 paper themes** (`Linen & Brown`, `Espresso Dark`, `Sage & Off-White`), and instant **`AR ↔ EN` (`RTL ↔ LTR`)** switching. |
| **Strict Platform Isolation** | `Instagram`, `Facebook`, `YouTube`, `Saved Music`, `To-Do`, and custom collections are strictly scoped across stats, search, extracted entities, watch plans, and assistant queries. |
| **Auto-Generated Paper Sub-Folders** | Opening any folder inspects its real contents and generates only populated sub-folders: **Places & Maps** (Google/Apple Maps links & location markers), **Tools & GitHub** (GitHub/GitLab/npm/PyPI/HuggingFace/arXiv & external links), and **Watch Plan** (time-boxed 15 / 30 / 60-minute unwatched queues). |
| **In-Card Read-Only AI Studio** | Inside any saved item's Reading Sheet, ask **Claude Code**, **Codex CLI**, **OpenCode**, **Gemini CLI**, or local **Ollama** directly about that post's transcript and extracted tools, with quick prompt chips, copyable code blocks, and one-click `+ Save to Notes`. |
| **Deep Bilingual Search (`Ctrl+K` / `/`)** | SQLite FTS5 candidate pre-filtering + Arabic diacritics/Alef/Ta-Marbuta/Alif-Maqsura/`ال` normalization + stopword removal + Arabic/English synonym expansion + weighted scoring + contextual snippets. |
| **Quick Capture & Built-In To-Do** | Drag & drop ZIP/JSON/HTML/CSV archives directly onto any folder, press `Ctrl+V` anywhere to capture a link into its platform folder, pin highlight quotes, write local notes, and manage To-Do buckets (`places`, `tools`, `watch`). |
| **Lossless Backup & Restore** | Export a full portable snapshot (`raff-backup.json`) covering `items`, `collections`, `collection_items`, `extracted_entities`, and `todos` — and re-upload it anytime to restore every flag (`watched`, `favorite`, `highlighted`, `personal_notes`, `completed`, `done`). Also exports clean Obsidian/Notion Markdown (`raff-backup.md`). |

---

## Supported Import & Export Formats

| Source | Accepted Formats | Notes |
| --- | --- | --- |
| **Instagram** | `.zip`, `saved_posts.html`, `saved_music.html`, `saved_posts.json`, `saved_music.json` | Fixes Meta UTF-8 Latin-1 mojibake automatically; separates Saved Music into its own isolated folder. |
| **Facebook** | `.zip`, `.json`, `.html` / `.htm` | Reads **strictly** saved-items files (`saved_items_and_collections` / `saves_and_collections`) — never ads, messages, security logs, or preferences. |
| **YouTube** | Google Takeout `.csv`, `.json` | Normalizes `youtu.be`, `shorts/`, and `m.youtube.com` links and strips tracking parameters. |
| **Documents & Links** | `.pdf`, `.md`, `.txt`, pasted URLs (`Ctrl+V` or Import dialog) | Extracts `http://` / `https://` links, detects platform automatically, and deduplicates by canonical URL. |
| **Raff Full Backup** | `raff-backup.json` | Full-snapshot export and foreign-key-remapped restore across all tables and user flags. |
| **Obsidian / Notion** | `raff-backup.md` | Structured Markdown grouped by category, plus To-Do, Places, and Tools checklists. |

*(Every archive import is checked for upload size `≤ 100 MB`, Zip Slip path traversal, entry count `≤ 5,000`, and uncompressed size `≤ 250 MB`.)*

---

## Quick Start (2 Steps)

### Windows (PowerShell)
```powershell
git clone https://github.com/salaheldindirect-ai/raff.git
cd raff
.\install.ps1
.\run.bat
```

### macOS / Linux
```bash
git clone https://github.com/salaheldindirect-ai/raff.git
cd raff
chmod +x install.sh run.sh
./install.sh
./run.sh
```

Then open **http://127.0.0.1:8000** in your browser.

- **Try immediately with safe demo data:**
  ```bash
  python raff.py import sample_data/demo_export.json
  ```
- **Optional offline video download & Whisper audio transcription:**
  Core installs stay fast and lightweight (`requirements.txt`). To enable the lazy background media/transcription worker (`yt-dlp`, `faster-whisper`, `imageio-ffmpeg`, `numpy`):
  ```bash
  pip install -r requirements-media.txt
  ```

---

## Connecting to AI Agents (MCP + Universal Skill)

Running `.\install.ps1` (or `./install.sh`) **automatically installs the universal Raff Skill and registers the local `raff` MCP server** for any detected agent — over local `stdio`, with **zero API keys and zero cloud uploads**:

| Agent | Automatic Setup by `install.ps1` / `install.sh` |
| --- | --- |
| **Claude Code** | Installs `~/.claude/skills/raff/SKILL.md` and runs `claude mcp add --scope user raff -- ...` |
| **OpenAI Codex CLI** | Installs `~/.agents/skills/raff/SKILL.md` and runs `codex mcp add raff -- ...` |
| **Google Antigravity** | Installs `~/.gemini/config/plugins/raff/` (`plugin.json`, `mcp_config.json`, `SKILL.md`) |
| **OpenCode** | Registers `mcp.raff` inside `~/.config/opencode/opencode.json` (with `.bak` backup) |

### Manual Setup (Claude Desktop / Cursor)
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

### Example Prompts
- *"Search my Raff archive for saved cafes and spots with Google Maps links"*
- *"Give me a topic brief on motion graphics tools I saved and add the top 3 to my To-Do folder"*
- *"Build a 15-minute watch plan from my unwatched AI reels"*

### MCP Tools Reference (13 Local `stdio` Tools)

| Tool | Purpose |
| --- | --- |
| `search_vault` | Deep Arabic/English search with synonym expansion and contextual match snippets. |
| `get_topic_brief` | Return full transcripts, captions, summaries, notes, and extracted entities for a topic. |
| `get_item` | Fetch full details for a single saved item by ID. |
| `vault_stats` | Archive statistics globally or scoped to a single platform. |
| `list_categories` | Thematic categories with item counts (global or per platform). |
| `build_watch_plan_tool` | Generate a time-boxed unwatched watch queue (minutes, category, platform). |
| `list_places_and_tools` | List extracted places (Google Maps links) and tools/GitHub repos. |
| `add_note` | Attach or update personal notes on a saved item. |
| `mark_item_status` | Update `watched`, `favorite`, or pinned `highlighted` / `highlight_text`. |
| `list_todos` | List tasks in the To-Do folder (`all`, `places`, `tools`, `watch`). |
| `add_todo` | Create a new To-Do task linked optionally to an item or URL. |
| `toggle_todo` | Mark a To-Do task done or open. |
| `export_markdown` | Export the entire archive, To-Do queue, and entity checklists as Markdown. |

---

## CLI Reference (`raff.py`)

| Command | Description |
| --- | --- |
| `python raff.py serve [--host 127.0.0.1] [--port 8000] [--reload]` | Start the local FastAPI web server. |
| `python raff.py import <file> [--platform auto] [--progress <path>]` | Import `.zip`, `.json`, `.html`, `.csv`, `.md`, `.txt`, `.pdf`, or `raff-backup.json`. |
| `python raff.py stats` | Print JSON archive statistics. |
| `python raff.py search "<query>" [--platform all] [--category all] [--limit 15]` | Run deep bilingual search across items and transcripts. |
| `python raff.py show <item_id>` | Print full details for a single item. |
| `python raff.py entities [--type all\|place\|tool] [--query <text>]` | List extracted places and tools. |
| `python raff.py plan [--minutes 15] [--category all] [--platform all]` | Generate a time-boxed watch plan. |
| `python raff.py ask "<question>" [--mode search\|agent\|ollama]` | Query the local search / AI assistant bridge. |
| `python raff.py note <item_id> "<text>"` | Save or update personal notes on an item. |
| `python raff.py export [--format markdown\|json] [--out <file>]` | Export the archive to Markdown or JSON. |

---

## Security, Architecture & Testing

Raff is **local-first and hardened against browser-originated localhost attacks and prompt injection**:

- **Loopback Binding & Network Guards:** Binds strictly to `127.0.0.1:8000` with middleware validating `Host` (DNS-rebinding guard), `Origin` + `Sec-Fetch-Site` on mutating requests (`POST`/`PATCH`/`PUT`/`DELETE` CSRF guard), and strict response headers (`Content-Security-Policy: script-src 'self'`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`).
- **Read-Only AI Execution & Prompt-Injection Isolation:** External/local AI CLIs run strictly read-only (`--tools WebSearch,WebFetch` for Claude; `-s read-only` for Codex), never auto-executing shell commands. Untrusted saved content is fenced inside `<untrusted_saved_content>...</untrusted_saved_content>`.
- **SSRF, Validation & Rate Limiting:** `ollama_url` is restricted to credential-free loopback `http(s)` endpoints (`127.0.0.1` / `localhost` / `::1`); all mutating endpoints enforce strict Pydantic v2 schemas (`backend/schemas.py`); AI endpoints are capped at **`10 req/min`** and **`2` concurrent requests** (`HTTP 429`).
- **Safe Ingestion & UI:** Parameterized SQLite queries, `esc()`/`safeHref()` (`http`/`https` only), canonical path-traversal guards on `/fonts/` and `/media/`, `100 MB` upload cap, Zip Slip rejection, and Zip Bomb guards (`5,000` entries / `250 MB` uncompressed).
- **Zero Telemetry & Zero External CDNs:** Fonts, icons, and assets are bundled locally; `.gitignore` blocks `data/`, `media/`, `.env*`, `*.db`, and personal exports.

See **[SECURITY.md](SECURITY.md)** for the full threat model and **[docs/ADR.md](docs/ADR.md)** for architecture decision records (`ADR-001` through `ADR-005`).

### Running Tests
The regression test suite runs strictly against an isolated temporary SQLite database and never touches your real archive:

```bash
python -m unittest discover -s tests -v
```

---

## Project Structure

```text
raff/
├── raff.py                        # Unified CLI & local server launcher
├── backend/
│   ├── app.py                     # FastAPI server, security middleware & REST API
│   ├── schemas.py                 # Strict Pydantic v2 request schemas & URL validators
│   ├── config.py                  # Paths (data/raff.db, legacy savevault.db detection) & settings
│   ├── database.py                # SQLite + FTS5 schema, scoped stats, backup restore
│   ├── search_engine.py           # Bilingual Arabic/English deep search & snippets
│   ├── categorizer.py             # Topic classifier & general Places/Tools extractor
│   └── exporters.py               # Markdown (Obsidian/Notion) & full JSON exporters
├── bridge/
│   └── assistant.py               # Read-only AI bridge (Search, Agent CLI, loopback Ollama)
├── frontend/
│   ├── index.html                 # Minimal single-row Archive Box UI (zero sidebar)
│   ├── theme-init.js              # Externalized FOUC-free theme & language initializer
│   ├── styles.css                 # Warm paper palettes, Espresso Dark & responsive dialogs
│   ├── app.js                     # Client controller, Reading Sheet & In-Card AI Studio
│   └── fonts/                     # Bundled offline Noto Kufi Arabic & Noto Sans Arabic
├── ingestion/                     # Instagram, Facebook, YouTube, PDF, Markdown & URL parsers
├── pipeline/                      # Optional lazy offline video download & Whisper worker
├── plugin/                        # Antigravity plugin manifest & SVG logo
├── skill/                         # Stdio MCP server (13 tools) + universal SKILL.md
├── tests/
│   └── test_security_and_restore.py # Security, CSRF/SSRF/CSP, rate-limit & restore tests
├── docs/
│   ├── ADR.md                     # Architecture Decision Records
│   └── raff-preview.png           # UI preview screenshot
├── sample_data/
│   └── demo_export.json           # Safe fictional demo export for quick testing
├── requirements.txt               # Lightweight core dependencies
├── requirements-media.txt         # Optional yt-dlp + faster-whisper + ffmpeg dependencies
├── install.ps1                    # Windows one-command installer & MCP auto-wirer
├── install.sh                     # macOS/Linux one-command installer & MCP auto-wirer
├── run.bat / run.sh               # Local server launchers
├── CONTRIBUTING.md                # Contribution guidelines
├── SECURITY.md                    # Security & privacy policy
└── LICENSE                        # MIT License
```

---

## Contributing & License

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md).

Released under the **MIT License** — see [LICENSE](LICENSE).
