#!/usr/bin/env bash
set -euo pipefail

DRY_RUN=0
if [[ "${1:-}" == "--dry-run" ]]; then
  DRY_RUN=1
fi

REPO_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_PY="$REPO_DIR/.venv/bin/python"
MCP_SCRIPT="$REPO_DIR/skill/mcp_server.py"

echo "=== Raff (رفّ المحفوظات) Open-Source Installer & MCP Auto-Wirer ==="
echo "Repository: $REPO_DIR"

if [[ ! -x "$VENV_PY" ]]; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would create .venv and install requirements.txt"
  else
    python3 -m venv "$REPO_DIR/.venv"
    "$VENV_PY" -m pip install -r "$REPO_DIR/requirements.txt"
  fi
fi

install_file() {
  local src="$1" dst="$2"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would copy $src -> $dst"
  else
    mkdir -p "$(dirname "$dst")"
    cp "$src" "$dst"
    echo "  Installed: $dst"
  fi
}

# 1. Google Antigravity Plugin
AG_PLUGINS="$HOME/.gemini/config/plugins"
if [[ -d "$AG_PLUGINS" ]]; then
  echo ""
  echo "[1/5] Installing Google Antigravity Plugin..."
  AG_DIR="$AG_PLUGINS/raff"
  install_file "$REPO_DIR/plugin/plugin.json" "$AG_DIR/plugin.json"
  install_file "$REPO_DIR/plugin/assets/logo.svg" "$AG_DIR/assets/logo.svg"
  install_file "$REPO_DIR/skill/SKILL.md" "$AG_DIR/skills/raff/SKILL.md"
  if [[ "$DRY_RUN" -eq 0 ]]; then
    cat > "$AG_DIR/mcp_config.json" <<EOF
{
  "mcpServers": {
    "raff": {
      "command": "$VENV_PY",
      "args": ["$MCP_SCRIPT"]
    }
  }
}
EOF
    echo "  Installed: $AG_DIR/mcp_config.json"
  else
    echo "[DryRun] Would write $AG_DIR/mcp_config.json"
  fi
fi

# 2. Universal Agent Skill (~/.agents/skills/raff)
echo ""
echo "[2/5] Installing Universal Agent Skill (~/.agents/skills/raff)..."
install_file "$REPO_DIR/skill/SKILL.md" "$HOME/.agents/skills/raff/SKILL.md"

# 3. Claude Code Skill + Automatic MCP Registration
if [[ -d "$HOME/.claude" ]] || command -v claude >/dev/null 2>&1; then
  echo ""
  echo "[3/5] Configuring Claude Code (Skill + MCP)..."
  install_file "$REPO_DIR/skill/SKILL.md" "$HOME/.claude/skills/raff/SKILL.md"
  if command -v claude >/dev/null 2>&1; then
    if [[ "$DRY_RUN" -eq 1 ]]; then
      echo "[DryRun] Would run: claude mcp add --scope user raff -- \"$VENV_PY\" \"$MCP_SCRIPT\""
    else
      claude mcp remove --scope user raff >/dev/null 2>&1 || true
      if claude mcp add --scope user raff -- "$VENV_PY" "$MCP_SCRIPT"; then
        echo "  Registered MCP 'raff' in Claude Code!"
      else
        echo "  Note: Run manually: claude mcp add --scope user raff -- \"$VENV_PY\" \"$MCP_SCRIPT\""
      fi
    fi
  fi
fi

# 4. OpenAI Codex CLI Automatic MCP Registration
echo ""
echo "[4/5] Configuring OpenAI Codex CLI..."
if command -v codex >/dev/null 2>&1; then
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would run: codex mcp add raff -- \"$VENV_PY\" \"$MCP_SCRIPT\""
  else
    codex mcp remove raff >/dev/null 2>&1 || true
    if codex mcp add raff -- "$VENV_PY" "$MCP_SCRIPT"; then
      echo "  Registered MCP 'raff' in Codex CLI!"
    else
      echo "  Note: Run manually: codex mcp add raff -- \"$VENV_PY\" \"$MCP_SCRIPT\""
    fi
  fi
else
  echo "  Codex CLI not detected. When installed, run:"
  echo "  codex mcp add raff -- \"$VENV_PY\" \"$MCP_SCRIPT\""
fi

# 5. OpenCode MCP config (~/.config/opencode/opencode.json)
OPENCODE_DIR="$HOME/.config/opencode"
if [[ -d "$OPENCODE_DIR" ]]; then
  echo ""
  echo "[5/5] Configuring OpenCode MCP..."
  OPENCODE_JSON="$OPENCODE_DIR/opencode.json"
  if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "[DryRun] Would register raff MCP in $OPENCODE_JSON"
  else
    "$VENV_PY" - "$OPENCODE_JSON" "$VENV_PY" "$MCP_SCRIPT" <<'PYEOF'
import json, shutil, sys
from pathlib import Path

cfg_path = Path(sys.argv[1])
venv_py = sys.argv[2]
mcp_script = sys.argv[3]
cfg = {}
if cfg_path.exists():
    shutil.copy2(cfg_path, str(cfg_path) + ".bak")
    parsed = json.loads(cfg_path.read_text(encoding="utf-8"))
    if isinstance(parsed, dict):
        cfg = parsed
cfg.setdefault("mcp", {})
cfg["mcp"]["raff"] = {
    "type": "local",
    "command": [venv_py, mcp_script],
    "enabled": True,
}
cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
PYEOF
    echo "  Updated: $OPENCODE_JSON (backup: opencode.json.bak)"
  fi
fi

echo ""
echo "Claude Desktop / Cursor MCP config:"
echo "  { \"mcpServers\": { \"raff\": { \"command\": \"$VENV_PY\", \"args\": [\"$MCP_SCRIPT\"] } } }"
echo ""
echo "Done! Run ./run.sh to launch Raff at http://127.0.0.1:8000"
