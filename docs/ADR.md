# Architecture Decision Records (ADR) — Raff (رفّ المحفوظات)

## ADR-001: Local-First Loopback SQLite Archive
- **Decision:** Store all user items, transcripts, collections, extracted entities, and To-Do tasks in a single local SQLite database (`data/raff.db`, with automatic detection of legacy `data/savevault.db`) served exclusively on `127.0.0.1:8000`.
- **Rationale:** Guarantees user data ownership, zero cloud hosting cost, and offline usability without external accounts or CDNs.
- **Rejected Alternatives:** Mandatory cloud database (breaks offline privacy and introduces multi-tenant auth/billing overhead).

## ADR-002: Strict Read-Only AI Agent Bridge + Untrusted Content Fencing
- **Decision:** Local CLI agent bridges (`claude`, `codex`, `opencode`, `gemini`) run strictly in read-only mode (`--tools WebSearch,WebFetch` for Claude; `-s read-only` for Codex). All third-party saved captions, transcripts, summaries, and entities are wrapped in `<untrusted_saved_content>...</untrusted_saved_content>` delimiters with explicit data-only instructions. Install commands are shown as copyable code blocks only.
- **Rationale:** Prevents indirect prompt injection from malicious social media captions or transcripts from escalating to arbitrary local shell execution (RCE).
- **Rejected Alternatives:** Auto-approved shell execution (`--permission-mode acceptEdits --allowedTools Bash` / `-s workspace-write --approve-for-me`).

## ADR-003: Optional Lazy Media & Transcription Pipeline
- **Decision:** Move heavy native packages (`yt-dlp`, `faster-whisper`, `imageio-ffmpeg`, `numpy`) into `requirements-media.txt`, import them lazily inside `pipeline/worker.py`, and start the background worker only when pending jobs exist or a download is explicitly requested.
- **Rationale:** Keeps the core install fast and lightweight while retaining offline video download & Whisper transcription for power users who opt in.
- **Rejected Alternatives:** Mandatory top-level imports of ML/media packages on server boot.

## ADR-004: Loopback CSRF, DNS Rebinding, SSRF & CSP Hardening
- **Decision:** Enforce a FastAPI security middleware validating `Host` (`127.0.0.1` / `localhost` / `::1`), checking `Origin` and `Sec-Fetch-Site` on mutating requests (`POST/PATCH/PUT/DELETE`), applying strict security headers (`Content-Security-Policy: script-src 'self'`, `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: no-referrer`), externalizing FOUC theme init into `frontend/theme-init.js`, restricting `ollama_url` to loopback `http(s)` endpoints, enforcing Pydantic request schemas, and rate-limiting AI endpoints (`10 req/min`, max `2` concurrent).
- **Rationale:** Localhost servers are still reachable by malicious browser tabs (CSRF / DNS rebinding) and SSRF payloads if unguarded.
- **Rejected Alternatives:** Assuming loopback binding alone provides full security against browser-originated attacks.

## ADR-005: Portable Full-Snapshot Backup & Restore (`raff-backup.json`)
- **Decision:** `GET /api/export/json` exports `items`, `collections`, `collection_items`, `extracted_entities`, and `todos`. Uploading that file back to `POST /api/ingest/upload` triggers `restore_raff_backup()`, which remaps foreign keys and preserves all user flags (`watched`, `favorite`, `highlighted`, `highlight_text`, `personal_notes`, entity `completed`/`notes`, todo `done`).
- **Rationale:** Guarantees lossless backup/restore and provides the shared data contract for any future static web/mobile PWA client.
- **Rejected Alternatives:** Treating backup JSON as raw Instagram export JSON (which dropped collections, todos, and completion state).

## ADR-006: Dual-Mode Storage Adapter (`server` ↔ `browser` PWA)
- **Decision:** Introduce `frontend/storage-adapter.js` so the exact same HTML/CSS/JS Archive Box UI runs seamlessly in two modes with zero UI duplication:
  1. **Desktop Server Mode (`server`):** Loopback FastAPI + SQLite + FTS5 + local MCP + CLI agents/Ollama.
  2. **Static Web & Mobile PWA Mode (`browser`):** 100% client-side IndexedDB vault (`raff_vault_v1`), offline Service Worker (`sw.js`), Web Share Target, and 1-tap AI Handoff (`ChatGPT`, `Claude`, `Gemini`, Copy Prompt, Mobile Share) hosted on GitHub Pages.
- **Rationale:** Serves both casual/mobile users (zero-install link that works offline and privately) and power users/developers (full SQLite, Whisper transcription, and Claude Code / Codex MCP integration), connected by the portable `raff-backup.json` schema.
- **Rejected Alternatives:** Maintaining a separate mobile frontend codebase or adding a mandatory hosted backend database.

## ADR-007: Zero-Dependency Streaming ZIP Reader (`DecompressionStream`)
- **Decision:** Parse Instagram and Facebook export ZIP archives directly in the browser by reading only the End of Central Directory (EOCD) and Central Directory entries (including ZIP64 support), enforcing `MAX_ZIP_ENTRIES = 5000`, `MAX_ZIP_UNCOMPRESSED_BYTES = 250 MB`, and path-traversal rejection, and decompressing **only** saved-items JSON/HTML files using Stored (`method 0`) or native `DecompressionStream("deflate-raw")` (`method 8`).
- **Rationale:** Avoids third-party JS dependencies/supply-chain risk and prevents OOM crashes when mobile users drop multi-gigabyte Meta export ZIPs that mostly contain photos/videos.
- **Rejected Alternatives:** Loading the entire ZIP archive via a bundled third-party library like JSZip.
