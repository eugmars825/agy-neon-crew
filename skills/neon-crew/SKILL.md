---
name: neon-crew
description: >-
  Unified 8-agent NeonCrew software delivery team on one shared board (Pico researcher, Dottie M3 designer, Kite developer, Moss GitHub reviewer, Fizz Playwright QA, Zeph Skaffold/Cloud Deploy manager, Echo Prometheus monitor, Inky release-please manager). Use when the user asks to run NeonCrew, coordinate specialized agents (Starter 3: Kite -> Fizz -> Echo, or Full 8), hand off bugs/hotfixes through a shared board, or orchestrate end-to-end build, QA, deploy prep, monitoring, and release workflows.
---

# NeonCrew — Unified 8-Agent Shared Board Skill

Coordinates **Pico**, **Dottie**, **Kite**, **Moss**, **Fizz**, **Zeph**, **Echo**, and **Inky** from one shared board (`.neon-crew/board.json` + `.neon-crew/BOARD.md`), matching the NeonCrew workflow while adapting automatically to locally installed CLIs and Antigravity native tools.

## Rollout Modes

- **`starter` (Default recommended for day-to-day tasks):** Runs the 3 core loop agents — **Kite** (code) → **Fizz** (QA) → **Echo** (monitor + hotfix feedback).
- **`full`:** Runs all 8 agents — **Pico** (research) + **Dottie** (M3 design) → **Kite** (code) → **Moss** (PR/diff review) → **Fizz** (QA) → **Zeph** (canary deploy prep) & **Inky** (release/changelog prep) → **Echo** (monitor + hotfix feedback).
- **`selective`:** Activate only the subset needed for the request while still tracking handoffs on `.neon-crew/BOARD.md`.

## Step 1: Run Tool Preflight

Check which native CLIs (`gemini`, `gh`, `playwright`, `skaffold`, `gcloud`, `prometheus`, `release-please`) exist and which Antigravity fallbacks will be used:

```powershell
python "$env:USERPROFILE\.gemini\config\plugins\neon-crew\skills\neon-crew\scripts\preflight.py" --workspace . --mode full
```

On macOS/Linux:

```bash
python3 ~/.gemini/config/plugins/neon-crew/skills/neon-crew/scripts/preflight.py --workspace . --mode full
```

Never block on missing optional CLIs — every agent has a built-in Antigravity fallback documented in [roster-and-playbooks.md](./references/roster-and-playbooks.md). Pass `--show-install` only if the user asks how to install missing tools.

## Step 2: Initialize the Shared Board

Create or inspect `.neon-crew/board.json` and `.neon-crew/BOARD.md` in the target workspace:

```powershell
python "$env:USERPROFILE\.gemini\config\plugins\neon-crew\skills\neon-crew\scripts\board.py" init --workspace . --goal "<goal>" --mode starter
```

Keep `.neon-crew/` untracked (avoid committing board state files unless the user explicitly asks).

## Step 3: Execute the Crew

Choose the orchestration engine that fits the task:

### Option A: `run_workflow` (Recommended for Autonomous End-to-End Runs)
Invoke Antigravity's `run_workflow` tool pointing directly to [crew_workflow.py](./scripts/crew_workflow.py):
- Set `ScriptPath` to the resolved path of `~/.gemini/config/plugins/neon-crew/skills/neon-crew/scripts/crew_workflow.py`.
- Pass `Args`:
  - `goal` *(required)*: Clear task specification.
  - `mode`: `"starter"` *(default)* or `"full"`.
  - `workspace`: Workspace path (defaults to primary workspace).
  - `max_rounds`: `2` *(capped at `3`)*.
  - `target_url`: Optional URL for Fizz browser QA & Echo latency probes.
  - `allow_deploy`: `false` *(default; keep Zeph dry-run unless user approves live rollout)*.
  - `allow_release`: `false` *(default; keep Inky changelog/draft-only unless user approves tags/releases)*.

### Option B: Direct Subagents + Shared Board (Best for Interactive / Browser UI Tasks)
When a step needs interactive webview inspection or close user check-ins, dispatch individual agents via `invoke_subagent` using their persona contracts in [roster-and-playbooks.md](./references/roster-and-playbooks.md):
- **Pico**: `research` subagent (`search_web`, `context7`, codebase reads).
- **Fizz** (when verifying a live UI): `browser` subagent (pass `Model="flash"`), or local `playwright` test runs.
- **Dottie / Kite / Moss / Zeph / Echo / Inky**: `self` subagent (or handle directly for quick 1–2 file steps).
Record every handoff and bounce via [board.py](./scripts/board.py) (`add`, `handoff`, `bounce`, `complete`).

### Option C: Antigravity `/swarm` Mode (Only If User Invokes `/swarm`)
Never start a swarm unprompted. When the user explicitly runs `/swarm`, follow the worker name and workspace mapping in [shared-board-schema.md](./references/shared-board-schema.md).

## Step 4: Handoffs, Hotfix Loops & Safety Gates

1. **Hotfix Bounces (`max_hotfix_rounds: 2`):** If **Moss**, **Fizz**, or **Echo** finds a real regression or blocker, log `board.py bounce --from <agent> --to kite --parent <id> --title ... --evidence ...` and route back to **Kite**. Stop and escalate to the user if round > 2 fails to converge.
2. **Production & Git Safety:**
   - **Zeph** must stay in manifest/dry-run validation unless `allow_deploy=True` or the user explicitly confirms live deployment.
   - **Inky** must only draft changelogs and validate `release-please` config unless `allow_release=True` or the user explicitly confirms creating tags/releases.
   - **Moss** must never auto-merge PRs or force-push branches without explicit user approval.

## Step 5: Report Final Shared Board State

Before writing the final response, run:

```powershell
python "$env:USERPROFILE\.gemini\config\plugins\neon-crew\skills\neon-crew\scripts\board.py" status --workspace .
```

Summarize completed tasks, verified test/QA commands, any bounced/resolved hotfixes, and exact links to modified files and `.neon-crew/BOARD.md`.

## Bundled Files

- [roster-and-playbooks.md](./references/roster-and-playbooks.md) — Detailed system prompts, CLI commands, fallbacks, and safety rules for all 8 agents.
- [shared-board-schema.md](./references/shared-board-schema.md) — Mermaid topology, `board.json` schema, `board.py` CLI usage, and optional `/swarm` mapping.
- [preflight.py](./scripts/preflight.py) — Detects `gh`, `gcloud`, `playwright`, `gemini`, `skaffold`, `prometheus`, `promtool`, `release-please`, `@material/web`, and native fallbacks.
- [board.py](./scripts/board.py) — Atomic `.neon-crew/board.json` + `.neon-crew/BOARD.md` state manager.
- [crew_workflow.py](./scripts/crew_workflow.py) — Ready-to-run `run_workflow` orchestrator supporting `starter` (3 agents) and `full` (8 agents).
