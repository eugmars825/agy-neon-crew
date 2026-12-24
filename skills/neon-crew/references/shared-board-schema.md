# NeonCrew Shared Board & Coordination Protocol

All 8 NeonCrew agents coordinate through one shared board at `<workspace>/.neon-crew/board.json` and its live rendered view `<workspace>/.neon-crew/BOARD.md`.

## Workflow Topology

```mermaid
flowchart LR
  P["Pico (brief)"] --> N["Orchestrator"]
  D["Dottie (mocks)"] --> N
  N -->|task| K["Kite (Developer)"]
  K -->|writing diff| M["Moss (Reviewer)"]
  M -->|review ok| F["Fizz (QA)"]
  M -->|merged| I["Inky (Release)"]
  F -->|tests pass| Z["Zeph (Canary Deploy)"]
  Z -->|rollout| E["Echo (Monitor)"]
  E -.->|"p95 spike / hotfix"| K
  F -.->|"QA fail / bug"| K
  M -.->|"review blocker"| K
```

## Rollout Modes

| Mode | Active Agents | When to Use |
| :--- | :--- | :--- |
| **`starter`** *(Default recommendation)* | `kite` → `fizz` → `echo` | Daily feature work, bug fixes, CLI/library tasks, fast iteration loops. |
| **`full`** | `pico`, `dottie`, `kite`, `moss`, `fizz`, `zeph`, `echo`, `inky` | Full-stack apps, UI features, PR-ready deliveries, canary/release prep. |
| **Selective squad** | Any subset on the shared board | Targeted pipelines (e.g., `pico` + `kite` + `moss` for backend PRs without UI/deploy). |

## `.neon-crew/board.json` Schema

```json
{
  "version": 1,
  "goal": "Short description of the shared mission",
  "mode": "starter",
  "active_agents": ["kite", "fizz", "echo"],
  "created_at": "2026-12-14T12:00:00+00:00",
  "updated_at": "2026-12-14T12:05:00+00:00",
  "max_hotfix_rounds": 2,
  "tasks": [
    {
      "id": "T-001",
      "title": "Implement health endpoint",
      "owner": "kite",
      "stage": "code",
      "status": "in_progress",
      "created_by": "neon",
      "handoff_from": "pico",
      "parent_id": "",
      "round": 1,
      "artifacts": ["src/app.py"],
      "notes": ["Unit tests passing"],
      "evidence": "",
      "updated_at": "2026-12-14T12:04:00+00:00"
    }
  ],
  "events": [
    {
      "ts": "2026-12-14T12:00:00+00:00",
      "agent": "neon",
      "action": "board_init",
      "task_id": "",
      "detail": "mode=starter"
    }
  ]
}
```

- **Valid `status` values**: `todo`, `in_progress`, `in_review`, `blocked`, `done`
- **Valid `stage` values**: `research`, `design`, `code`, `review`, `qa`, `deploy`, `monitor`, `release`, `hotfix`

## `board.py` CLI Reference

Run with `python ~/.gemini/config/skills/neon-crew/scripts/board.py <subcommand> ...`:

- **Initialize board**:
  `board.py init --workspace . --goal "<goal>" --mode starter|full --max-rounds 2`
- **Add task**:
  `board.py add --workspace . --title "<title>" --owner kite --stage code --from pico --note "<context>"`
- **Hand off task**:
  `board.py handoff --workspace . --id T-001 --to fizz --stage qa --by kite --artifacts "src/app.py" --note "Ready for QA"`
- **Bounce bug / latency spike back to Kite**:
  `board.py bounce --workspace . --from echo --to kite --parent T-001 --title "Hotfix p95 spike" --evidence "p95=620ms > 300ms"`
- **Mark complete**:
  `board.py complete --workspace . --id T-001 --by inky --note "Prepared changelog"`
- **Log standalone event**:
  `board.py event --workspace . --agent pico --action "reading_docs" --id T-001 --detail "Checked API limits"`
- **Print board status**:
  `board.py status --workspace . [--json]`

## Loop Cap, Escalation & Git Hygiene

1. **Hotfix Loop Cap (`max_hotfix_rounds: 2`)**: If Moss, Fizz, or Echo bounces a task past `round > max_hotfix_rounds`, stop looping automatically, mark the ticket `blocked`, and escalate to the user with the latest failing evidence.
2. **Evidence Required for Handoffs**: Never hand off from Kite to Moss/Fizz without stating exact files changed and test commands run; never bounce from Echo/Fizz without measured logs, stack traces, or latency numbers.
3. **Git Hygiene**: Keep `.neon-crew/` out of product commits unless the user asks to check board history into the repo (add `.neon-crew/` to `.git/info/exclude` or `.gitignore` if keeping the repo clean).

## Optional `/swarm` Roster Mapping

> Use Antigravity `/swarm` **ONLY** when the user explicitly invokes `/swarm` in chat. Otherwise execute via `run_workflow` ([crew_workflow.py](../scripts/crew_workflow.py)) or standard subagents.

| Roster Name | Agent | Swarm `workspace` | Brief Focus |
| :--- | :--- | :--- | :--- |
| `pico` | Researcher | `inherit` (read-only) | Docs, API contracts, codebase constraints; write `brief` to board |
| `dottie` | Designer | `inherit` (read-only) | M3 semantic tokens & UI specs; write `mocks` to board |
| `kite` | Developer | `share` (or `inherit` if single coder) | Implement code/fixes, run tests, report diff |
| `moss` | Reviewer | `inherit` (read-only) | Review diff & CI workflows; approve or bounce blockers |
| `fizz` | QA Engineer | `inherit` (read-only) | Run Playwright/integration QA; pass or bounce failures |
| `zeph` | Deployment Mgr | `inherit` (read-only unless approved) | Skaffold/Cloud Deploy canary validation (dry-run default) |
| `echo` | Monitor | `inherit` (read-only) | Prometheus/PromQL & latency probes; bounce p95 regressions |
| `inky` | Release Mgr | `inherit` (read-only unless approved) | Changelog, version bump, `release-please` prep |
