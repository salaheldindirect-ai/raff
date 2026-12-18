# Contributing to Raff (رفّ المحفوظات)

Thank you for helping make **Raff (رفّ المحفوظات)** better!

## Ways to Contribute
1. **New Platform Parsers (`ingestion/`)**: Add support for TikTok, X/Twitter bookmarks, Reddit Saved, or Pocket/Raindrop exports with canonical URL deduplication.
2. **Search Synonyms (`backend/search_engine.py`)**: Expand bilingual Arabic/English and dialect synonym groups (`RAW_SYNONYM_GROUPS`).
3. **Agent Integrations (`plugin/`, `skill/`, `bridge/`)**: Add install helpers or adapters for new MCP-compatible coding agents.
4. **UI & Accessibility (`frontend/`)**: Keep the warm archival paper aesthetic (zero emojis, 1.5px stroke monochrome SVGs, full RTL/LTR support, and zero external CDN dependencies) so Raff stays 100% offline-ready.

## Local Development
```bash
python -m venv .venv
.venv/Scripts/activate   # or source .venv/bin/activate
pip install -r requirements.txt
python raff.py import sample_data/demo_export.json
python raff.py serve --reload
```
