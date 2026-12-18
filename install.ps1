param(
  [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoDir = (Resolve-Path $PSScriptRoot).Path
$VenvPy = Join-Path $RepoDir ".venv\Scripts\python.exe"
$McpScript = Join-Path $RepoDir "skill\mcp_server.py"

Write-Host "=== Raff (رفّ المحفوظات) Open-Source Installer & MCP Auto-Wirer ===" -ForegroundColor Cyan
Write-Host "Repository: $RepoDir"

if (-not (Test-Path $VenvPy)) {
  if ($DryRun) {
    Write-Host "[DryRun] Would create .venv and install requirements.txt"
  } else {
    Write-Host "Creating .venv and installing dependencies..."
    if (Get-Command uv -ErrorAction SilentlyContinue) {
      uv venv --python 3.12 (Join-Path $RepoDir ".venv")
      uv pip install --python $VenvPy -r (Join-Path $RepoDir "requirements.txt")
    } else {
      python -m venv (Join-Path $RepoDir ".venv")
      & $VenvPy -m pip install -r (Join-Path $RepoDir "requirements.txt")
    }
  }
}

function Ensure-Dir([string]$Path) {
  if (-not $DryRun) {
    New-Item -ItemType Directory -Force -Path $Path | Out-Null
  }
}

function Write-SafeFile([string]$Path, [string]$Content) {
  if ($DryRun) {
    Write-Host "[DryRun] Would write: $Path"
  } else {
    Ensure-Dir (Split-Path -Parent $Path)
    [System.IO.File]::WriteAllText($Path, $Content, [System.Text.UTF8Encoding]::new($false))
    Write-Host "  Installed: $Path" -ForegroundColor Green
  }
}

$SkillContent = Get-Content (Join-Path $RepoDir "skill\SKILL.md") -Raw -Encoding UTF8

# 1. Google Antigravity Plugin (~/.gemini/config/plugins/raff)
$AgPluginsRoot = Join-Path $env:USERPROFILE ".gemini\config\plugins"
if (Test-Path $AgPluginsRoot) {
  Write-Host "`n[1/5] Installing Google Antigravity Plugin..."
  $AgPluginDir = Join-Path $AgPluginsRoot "raff"
  Ensure-Dir (Join-Path $AgPluginDir "assets")
  Ensure-Dir (Join-Path $AgPluginDir "skills\raff")

  if (-not $DryRun) {
    Copy-Item (Join-Path $RepoDir "plugin\plugin.json") (Join-Path $AgPluginDir "plugin.json") -Force
    Copy-Item (Join-Path $RepoDir "plugin\assets\logo.svg") (Join-Path $AgPluginDir "assets\logo.svg") -Force
    Copy-Item (Join-Path $RepoDir "skill\SKILL.md") (Join-Path $AgPluginDir "skills\raff\SKILL.md") -Force
  } else {
    Write-Host "[DryRun] Would copy plugin.json, logo.svg, SKILL.md to $AgPluginDir"
  }

  $AgMcpJson = @{
    mcpServers = @{
      raff = @{
        command = $VenvPy
        args = @($McpScript)
      }
    }
  } | ConvertTo-Json -Depth 5
  Write-SafeFile (Join-Path $AgPluginDir "mcp_config.json") $AgMcpJson
}

# 2. Universal Agent Skill (~/.agents/skills/raff — Antigravity, Codex, OpenCode)
$AgentsSkillsDir = Join-Path $env:USERPROFILE ".agents\skills\raff"
Write-Host "`n[2/5] Installing Universal Agent Skill (~/.agents/skills/raff)..."
Write-SafeFile (Join-Path $AgentsSkillsDir "SKILL.md") $SkillContent

# 3. Claude Code Skill + Automatic MCP Registration
$ClaudeDir = Join-Path $env:USERPROFILE ".claude"
$HasClaudeCli = [bool](Get-Command claude -ErrorAction SilentlyContinue)
if ((Test-Path $ClaudeDir) -or $HasClaudeCli) {
  Write-Host "`n[3/5] Configuring Claude Code (Skill + MCP)..."
  Write-SafeFile (Join-Path $ClaudeDir "skills\raff\SKILL.md") $SkillContent
  if ($HasClaudeCli) {
    if ($DryRun) {
      Write-Host "[DryRun] Would run: claude mcp add --scope user raff -- `"$VenvPy`" `"$McpScript`""
    } else {
      try {
        & claude mcp remove --scope user raff 2>$null | Out-Null
      } catch {}
      try {
        & claude mcp add --scope user raff -- $VenvPy $McpScript
        Write-Host "  Registered MCP 'raff' in Claude Code!" -ForegroundColor Green
      } catch {
        Write-Host "  Note: Could not auto-register Claude Code MCP. Run manually:" -ForegroundColor Yellow
        Write-Host "  claude mcp add --scope user raff -- `"$VenvPy`" `"$McpScript`""
      }
    }
  } else {
    Write-Host "  To register MCP once Claude Code is installed, run:" -ForegroundColor Yellow
    Write-Host "  claude mcp add --scope user raff -- `"$VenvPy`" `"$McpScript`""
  }
}

# 4. OpenAI Codex CLI Automatic MCP Registration
$HasCodexCli = [bool](Get-Command codex -ErrorAction SilentlyContinue)
Write-Host "`n[4/5] Configuring OpenAI Codex CLI..."
if ($HasCodexCli) {
  if ($DryRun) {
    Write-Host "[DryRun] Would run: codex mcp add raff -- `"$VenvPy`" `"$McpScript`""
  } else {
    try {
      & codex mcp remove raff 2>$null | Out-Null
    } catch {}
    try {
      & codex mcp add raff -- $VenvPy $McpScript
      Write-Host "  Registered MCP 'raff' in Codex CLI!" -ForegroundColor Green
    } catch {
      Write-Host "  Note: Could not auto-register Codex MCP. Add to ~/.codex/config.toml:" -ForegroundColor Yellow
      Write-Host "    [mcp_servers.raff]"
      Write-Host "    command = `"$($VenvPy.Replace('\','\\'))`""
      Write-Host "    args = [`"$($McpScript.Replace('\','\\'))`"]"
    }
  }
} else {
  Write-Host "  Codex CLI not detected. When installed, run:" -ForegroundColor DarkGray
  Write-Host "  codex mcp add raff -- `"$VenvPy`" `"$McpScript`""
}

# 5. OpenCode MCP config (~/.config/opencode/opencode.json) + Claude Desktop / Cursor snippets
$OpenCodeDir = Join-Path $env:USERPROFILE ".config\opencode"
if (Test-Path $OpenCodeDir) {
  Write-Host "`n[5/5] Configuring OpenCode MCP..."
  $OpenCodeJson = Join-Path $OpenCodeDir "opencode.json"
  if ($DryRun) {
    Write-Host "[DryRun] Would register raff MCP in $OpenCodeJson"
  } elseif (Test-Path $VenvPy) {
    $mergePy = @'
import json, shutil, sys
from pathlib import Path

cfg_path = Path(sys.argv[1])
venv_py = sys.argv[2]
mcp_script = sys.argv[3]
cfg = {}
if cfg_path.exists():
    shutil.copy2(cfg_path, str(cfg_path) + ".bak")
    try:
        parsed = json.loads(cfg_path.read_text(encoding="utf-8-sig"))
        if isinstance(parsed, dict):
            cfg = parsed
    except Exception:
        sys.exit(2)
cfg.setdefault("mcp", {})
cfg["mcp"]["raff"] = {
    "type": "local",
    "command": [venv_py, mcp_script],
    "enabled": True,
}
cfg_path.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")
'@
    $mergePy | & $VenvPy - $OpenCodeJson $VenvPy $McpScript
    if ($LASTEXITCODE -eq 0) {
      Write-Host "  Updated: $OpenCodeJson (backup: opencode.json.bak)" -ForegroundColor Green
    } else {
      Write-Host "  Warning: Could not parse existing opencode.json; backup saved." -ForegroundColor Yellow
    }
  }
}

Write-Host "`nClaude Desktop (%APPDATA%\Claude\claude_desktop_config.json) / Cursor (.cursor/mcp.json):" -ForegroundColor Cyan
Write-Host "  { `"mcpServers`": { `"raff`": { `"command`": `"$($VenvPy.Replace('\','\\'))`", `"args`": [`"$($McpScript.Replace('\','\\'))`"] } } }"
Write-Host "`nDone! Run '.\run.bat' to launch Raff at http://127.0.0.1:8000" -ForegroundColor Cyan
