# Security & Privacy Policy — Raff (رفّ المحفوظات)

Raff is built **offline-first** and **privacy-by-design** so your saved posts, transcripts, places, notes, and To-Do lists never leave your machine.

## Architecture & Security Guarantees

1. **100% Local Loopback Binding (`127.0.0.1`)**
   - `raff.py serve` binds strictly to `127.0.0.1:8000` by default. It is unreachable from your local Wi-Fi network or the public internet unless you explicitly override `--host`.
2. **Zero Telemetry, Zero Cloud Accounts, Zero External CDNs**
   - All fonts (`Noto Kufi Arabic`, `Noto Sans Arabic`), monochrome SVG icons, SQLite FTS5 index, and frontend assets are bundled locally inside `frontend/`.
   - No analytics, trackers, or third-party scripts are ever loaded.
3. **Zero API Keys Required for AI Agents (Local `stdio` MCP)**
   - The MCP server (`skill/mcp_server.py`) communicates strictly over local `stdio` with Claude Code, Claude Desktop, OpenAI Codex CLI, Google Antigravity, or OpenCode using your local SQLite database.
4. **Built-In Defenses**
   - **SQL Injection Prevention:** Every query in `backend/database.py` uses parameterized SQL statements.
   - **XSS & URL Protocol Sanitization:** All rendered user/archive text passes through `esc()`, and external links are validated by `safeHref()` (`http://` and `https://` only — blocking `javascript:` and `data:` URIs).
   - **Path Traversal Guard:** `/fonts/{filename}` and `/media/{filename}` resolve canonical paths and reject any access outside their strict target directories.
   - **Upload & Zip Bomb Guards:** Uploads are capped at `100 MB` (`HTTP 413`), malformed ZIP/JSON archives return clean `HTTP 400` responses, and ZIP archives are checked before parsing for entry count (`≤ 5,000`), total uncompressed size (`≤ 250 MB`), and unsafe path-traversal entries.
5. **Personal Data Never Committed**
   - `.gitignore` excludes `data/`, `media/`, `*.db`, `*.db-wal`, `*.db-shm`, `.venv/`, and generated videos so personal exports stay strictly on your local drive.

## Reporting a Vulnerability

If you discover a security issue in Raff, please open a private security advisory on GitHub (or contact the maintainer directly) with reproduction steps instead of posting exploit details publicly. We will investigate and patch it promptly.
