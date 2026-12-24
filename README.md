<p align="center">
  <img src="assets/icon.png" alt="NeonCrew Icon" width="96" height="96" />
</p>

<h1 align="center">NeonCrew</h1>

<p align="center">
  <strong>Unified 8-agent software delivery team coordinating research, design, code, review, QA, deploy prep, releases, and monitoring on one shared board (<code>/neon-crew</code>).</strong>
</p>

<p align="center">
  <a href="https://github.com/eugmars825/agy-neon-crew/releases/tag/v1.0.0"><strong>Download Release (v1.0.0)</strong></a>
  ·
  <a href="#commands--contents"><strong>Commands</strong></a>
  ·
  <a href="#installation"><strong>Install Guide</strong></a>
  ·
  <a href="LICENSE"><strong>MITNC-1.0</strong></a>
</p>

<p align="center">
  <img src="assets/preview.png" alt="NeonCrew 8-agent delivery topology diagram showing Pico, Dottie, Kite, Moss, Fizz, Zeph, Inky, and Echo with the hotfix bounce loop back to Kite" width="880" /><br />
  <em>Shared-board delivery pipeline: supports <code>starter</code> (3-agent) and <code>full</code> (8-agent) modes with a bounded hotfix bounce loop back to Kite.</em>
</p>

---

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
