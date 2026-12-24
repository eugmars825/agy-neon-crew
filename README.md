# NeonCrew (8-Agent Shared Board Team)

[![Version](https://img.shields.io/badge/version-v1.0.0-blue?style=flat)](https://github.com/eugmars825/agy-neon-crew/releases/tag/v1.0.0)
[![Antigravity Plugin](https://img.shields.io/badge/Antigravity-plugin-1f2937?style=flat)](https://github.com/eugmars825/agy-neon-crew)
[![License: MITNC-1.0](https://img.shields.io/badge/License-MITNC--1.0-red?style=flat)](LICENSE)

Packages the **8-agent NeonCrew software delivery team** (Pico, Dottie, Kite, Moss, Fizz, Zeph, Echo, Inky) onto one shared board (`.neon-crew/board.json` + `.neon-crew/BOARD.md`), complete with tool preflight, atomic board CLI, and a `run_workflow` orchestrator.

## Sources & Attribution

- 8-agent NeonCrew architecture: [@jonson_coder on X](https://x.com/jonson_coder/status/2132138303201919478)

## Commands & Contents

| Command / File | What It Provides |
| :--- | :--- |
| `/neon-crew` | Orchestrates `starter` (3-agent), `full` (8-agent), or `selective` delivery loops with hotfix bounce tracking and safety gates |
| `scripts/preflight.py` | Detects installed CLIs (`gh`, `gcloud`, `playwright`, `gemini`, `skaffold`, `prometheus`, `release-please`) and native fallbacks |
| `scripts/board.py` | Atomic `.neon-crew/board.json` and `.neon-crew/BOARD.md` state manager |
| `scripts/crew_workflow.py` | Ready-to-run `run_workflow` orchestrator supporting `starter` and `full` modes |

## Installation

### 1. Antigravity CLI

```bash
agy plugin install https://github.com/eugmars825/agy-neon-crew
```

### 2. Windows (PowerShell)

Clone this repo (or extract the release ZIP) and run:

```powershell
.\scripts\install-windows.ps1
```

Pass `-Clean` to remove any previous `neon-crew` folder first.

### 3. macOS / Linux

```bash
chmod +x ./scripts/install-macos.sh
./scripts/install-macos.sh
```

Pass `--clean` to remove any previous `neon-crew` folder first.

### 4. Release ZIP (`v1.0.0`)

Download `neon-crew-antigravity-plugin-v1.0.0.zip` and `SHA256SUMS.txt` from the [v1.0.0 Release](https://github.com/eugmars825/agy-neon-crew/releases/tag/v1.0.0), verify the checksum, and extract `neon-crew/` into:
- **Windows:** `%USERPROFILE%\.gemini\config\plugins\neon-crew\`
- **macOS / Linux:** `~/.gemini/config/plugins/neon-crew/`

After installing, **fully quit and restart Antigravity** so the plugin and slash commands appear in the `/` menu and **Plugins > Installed**.

## Quick Prompts

- `/neon-crew run starter mode (Kite -> Fizz -> Echo) to implement and verify my feature`
- `/neon-crew run tool preflight and initialize the shared board for this workspace`
- `/neon-crew coordinate the full 8-agent delivery loop with hotfix bounce tracking`

## License

Licensed under the **MIT + NO CLAUDE License (`MITNC-1.0`)**. See [LICENSE](LICENSE) for full terms and Section 2 exclusions.
