# Security & Privacy Policy — Raff (رفّ المحفوظات)

Raff keeps your local archive, database, full-text search, and UI **100% offline on your machine**. When you explicitly trigger an optional AI query, only the queried item or matching snippet is sent to the provider you chose (local Ollama keeps everything offline; external CLIs like `claude`, `codex`, or `gemini` send that prompt to their respective provider).

## Architecture & Security Guarantees

1. **Local Loopback Binding & Browser-Origin Guards (`127.0.0.1`)**
   - `raff.py serve` binds strictly to `127.0.0.1:8000` by default — unreachable from your local Wi-Fi network or the public internet unless you explicitly override `--host`.
   - `security_guard_middleware` in `backend/app.py` protects against localhost browser attacks:
     - **DNS Rebinding Guard:** Validates the `Host` header against `127.0.0.1`, `localhost`, and `::1` (`HTTP 403` otherwise).
     - **CSRF Guard:** Checks `Origin` (matching scheme, loopback host, and port) and `Sec-Fetch-Site` (`same-origin` or `none`) on all mutating HTTP methods (`POST`, `PATCH`, `PUT`, `DELETE`).
     - **Strict Security Headers:** Sends `Content-Security-Policy` (`default-src 'self'; script-src 'self'; ... frame-ancestors 'none'; base-uri 'self'; form-action 'self'`), `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: no-referrer`. Theme initialization is externalized into `frontend/theme-init.js` with zero inline scripts.
2. **Zero Telemetry, Zero Raff Cloud Accounts, Zero External CDNs**
   - All fonts (`Noto Kufi Arabic`, `Noto Sans Arabic`), monochrome SVG icons, SQLite FTS5 index, and frontend assets are bundled locally inside `frontend/`.
   - No analytics, trackers, or third-party scripts are ever loaded.
3. **Read-Only AI Agent Mode, Prompt-Injection Isolation & Rate Limiting**
   - Local CLI bridges (`claude`, `codex`, `opencode`, `gemini`) run strictly in **read-only mode** (`--tools WebSearch,WebFetch` for Claude; `-s read-only` for Codex). Raff never grants auto-approved shell execution (`Bash` / `workspace-write`) to prompts containing untrusted saved captions or transcripts.
   - All third-party saved fields (`title`, `summary`, `caption`, `transcript`, `entities`) are fenced inside `<untrusted_saved_content>...</untrusted_saved_content>` delimiters with explicit instructions to treat them as untrusted data only.
   - Install/download commands are always returned as copyable code blocks so you review them before running anything.
   - AI endpoints (`/api/assistant/ask`, `/api/items/{item_id}/ask`) are rate-limited to **`10` requests per `60` seconds** with a **`BoundedSemaphore(2)`** concurrency cap (`HTTP 429`).
4. **SSRF Protection on Local Ollama**
   - `validate_ollama_url()` in `bridge/assistant.py` enforces strict credential-free loopback `http`/`https` URLs (`localhost`, `127.0.0.1`, `::1`), rejecting `file://`, remote hosts, cloud metadata IPs, and embedded credentials.
5. **Zero API Keys Required for Local `stdio` MCP**
   - The MCP server (`skill/mcp_server.py`) communicates strictly over local `stdio` with Claude Code, Claude Desktop, OpenAI Codex CLI, Google Antigravity, or OpenCode using your local SQLite database.
6. **Built-In Defenses**
   - **Strict Input Validation:** All mutating endpoints validate payloads through Pydantic v2 schemas in `backend/schemas.py` with length caps and `http`/`https`-only URL validation.
   - **SQL Injection Prevention:** Every query in `backend/database.py` and `backend/search_engine.py` uses parameterized SQL statements with chunked `IN` clauses.
   - **XSS & URL Protocol Sanitization:** All rendered user/archive text passes through `esc()`, and external links are validated by `safeHref()` (`http://` and `https://` only — blocking `javascript:` and `data:` URIs).
   - **Path Traversal Guard:** `/fonts/{filename}` and `/media/{filename}` resolve canonical paths and reject any access outside their strict target directories.
   - **Upload, Zip Slip & Zip Bomb Guards:** Uploads are capped at `100 MB` (`HTTP 413`), malformed ZIP/JSON archives return clean `HTTP 400` responses, and ZIP archives are validated before parsing for entry count (`≤ 5,000`), total uncompressed size (`≤ 250 MB`), and unsafe path-traversal entries.
7. **Personal Data & Secrets Never Committed**
   - `.gitignore` excludes `data/`, `media/`, `.env`, `.env.*`, `*.db`, `*.db-wal`, `*.db-shm`, `.venv/`, and generated videos so personal exports and secrets stay strictly on your local drive.

## Reporting a Vulnerability

If you discover a security issue in Raff, please open a private security advisory on GitHub (or contact the maintainer directly) with reproduction steps instead of posting exploit details publicly. We will investigate and patch it promptly.
