# Antigravity `run_workflow` script for NeonCrew (Starter 3 or Full 8).
# Runs with injected workflow primitives: phase, agent, parallel, log, args, WORKSPACES.

import json
import os
import subprocess
import sys
from pathlib import Path

goal = str(args.get("goal") or "").strip()
if not goal:
    raise ValueError("Pass Args={'goal': '...'} to launch NeonCrew.")

mode = str(args.get("mode") or "starter").strip().lower()
if mode not in ("starter", "full"):
    raise ValueError("Args['mode'] must be 'starter' or 'full'.")

default_ws = WORKSPACES[0] if WORKSPACES else os.getcwd()
workspace = str(Path(args.get("workspace") or default_ws).resolve())
model = str(args.get("model") or "inherit")
max_rounds = min(max(int(args.get("max_rounds") or 2), 1), 3)
allow_deploy = bool(args.get("allow_deploy", False))
allow_release = bool(args.get("allow_release", False))
target_url = str(args.get("target_url") or "").strip()

skill_dir = Path(
    args.get("skill_dir")
    or (Path.home() / ".gemini" / "config" / "skills" / "neon-crew")
).resolve()
preflight_py = skill_dir / "scripts" / "preflight.py"
board_py = skill_dir / "scripts" / "board.py"

if not preflight_py.is_file() or not board_py.is_file():
    raise FileNotFoundError(f"NeonCrew scripts missing under {skill_dir}")


def run_helper(script: Path, helper_args: list[str]) -> str:
    proc = subprocess.run(
        [sys.executable, str(script), *helper_args],
        cwd=workspace,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(
            f"{script.name} {' '.join(helper_args)} failed ({proc.returncode}): {proc.stderr or proc.stdout}"
        )
    return proc.stdout.strip()


PICO_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "api_references": {"type": "array", "items": {"type": "string"}},
        "constraints": {"type": "array", "items": {"type": "string"}},
        "risks": {"type": "array", "items": {"type": "string"}},
        "recommended_approach": {"type": "string"},
    },
    "required": ["summary", "api_references", "constraints", "risks", "recommended_approach"],
}

DOTTIE_SCHEMA = {
    "type": "object",
    "properties": {
        "design_tokens": {
            "type": "object",
            "additionalProperties": {"type": "string"},
        },
        "components": {"type": "array", "items": {"type": "string"}},
        "states_checklist": {"type": "array", "items": {"type": "string"}},
        "layout_notes": {"type": "string"},
    },
    "required": ["design_tokens", "components", "states_checklist", "layout_notes"],
}

KITE_SCHEMA = {
    "type": "object",
    "properties": {
        "summary": {"type": "string"},
        "files_changed": {"type": "array", "items": {"type": "string"}},
        "tests_run": {"type": "array", "items": {"type": "string"}},
        "tests_passed": {"type": "boolean"},
        "notes": {"type": "string"},
    },
    "required": ["summary", "files_changed", "tests_run", "tests_passed", "notes"],
}

MOSS_SCHEMA = {
    "type": "object",
    "properties": {
        "approved": {"type": "boolean"},
        "blocking_issues": {"type": "array", "items": {"type": "string"}},
        "suggestions": {"type": "array", "items": {"type": "string"}},
        "pr_ready": {"type": "boolean"},
    },
    "required": ["approved", "blocking_issues", "suggestions", "pr_ready"],
}

FIZZ_SCHEMA = {
    "type": "object",
    "properties": {
        "passed": {"type": "boolean"},
        "checks_run": {"type": "array", "items": {"type": "string"}},
        "failures": {"type": "array", "items": {"type": "string"}},
        "reproduction_steps": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["passed", "checks_run", "failures", "reproduction_steps"],
}

ZEPH_SCHEMA = {
    "type": "object",
    "properties": {
        "mode": {"type": "string", "enum": ["dry_run", "live"]},
        "manifests_checked": {"type": "array", "items": {"type": "string"}},
        "rollout_plan": {"type": "array", "items": {"type": "string"}},
        "ready_to_ship": {"type": "boolean"},
        "blockers": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["mode", "manifests_checked", "rollout_plan", "ready_to_ship", "blockers"],
}

ECHO_SCHEMA = {
    "type": "object",
    "properties": {
        "healthy": {"type": "boolean"},
        "metrics": {
            "type": "object",
            "additionalProperties": {"type": "string"},
        },
        "anomalies": {"type": "array", "items": {"type": "string"}},
        "hotfix_required": {"type": "boolean"},
        "hotfix_brief": {"type": "string"},
    },
    "required": ["healthy", "metrics", "anomalies", "hotfix_required", "hotfix_brief"],
}

INKY_SCHEMA = {
    "type": "object",
    "properties": {
        "version_suggestion": {"type": "string"},
        "changelog_markdown": {"type": "string"},
        "config_files": {"type": "array", "items": {"type": "string"}},
        "release_ready": {"type": "boolean"},
        "notes": {"type": "string"},
    },
    "required": ["version_suggestion", "changelog_markdown", "config_files", "release_ready", "notes"],
}


phase("Preflight & Shared Board")
preflight = json.loads(
    run_helper(preflight_py, ["--workspace", workspace, "--mode", mode, "--json"])
)
run_helper(
    board_py,
    [
        "init",
        "--workspace",
        workspace,
        "--goal",
        goal,
        "--mode",
        mode,
        "--max-rounds",
        str(max_rounds),
        "--force",
    ],
)
active_keys = ["kite", "fizz", "echo"] if mode == "starter" else list(preflight["agents"].keys())
log("Workspace:", workspace)
for k in active_keys:
    info = preflight["agents"][k]
    log(f"  {info['name']} ({info['role']}): {info['status']} -> {info['detected']}")

run_helper(
    board_py,
    [
        "add",
        "--workspace",
        workspace,
        "--id",
        "T-001",
        "--title",
        goal[:120],
        "--owner",
        "pico" if mode == "full" else "kite",
        "--stage",
        "research" if mode == "full" else "code",
        "--status",
        "in_progress",
        "--from",
        "neon",
        "--note",
        f"Workflow started in {mode} mode",
    ],
)


pico_brief = None
dottie_mocks = None

if mode == "full":
    phase("Discovery & Design (Pico + Dottie)")
    pico_exec = preflight["agents"]["pico"]["execution_mode"]
    dottie_exec = preflight["agents"]["dottie"]["execution_mode"]
    pico_brief, dottie_mocks = await parallel(
        [
            agent(
                f"You are Pico, Researcher on NeonCrew. Workspace: {workspace}.\n"
                f"Goal: {goal}\n"
                f"Available toolchain: {pico_exec}.\n"
                "Inspect the codebase and references/APIs needed before coding begins. "
                "Return concise constraints, API references, risks, and the recommended implementation approach.",
                schema=PICO_SCHEMA,
                role="Pico (Researcher)",
                type_name="research",
                workspace="inherit",
                model=model,
            ),
            agent(
                f"You are Dottie, Designer on NeonCrew. Workspace: {workspace}.\n"
                f"Goal: {goal}\n"
                f"Available toolchain: {dottie_exec}.\n"
                "Determine if this task includes UI work; if not, keep UI notes minimal ('No UI changes required'). "
                "If UI is involved, produce Material Design 3 semantic tokens (60-30-10), component specs, and interactive state coverage.",
                schema=DOTTIE_SCHEMA,
                role="Dottie (Designer)",
                type_name="self",
                workspace="inherit",
                model=model,
            ),
        ]
    )
    run_helper(
        board_py,
        [
            "event",
            "--workspace",
            workspace,
            "--agent",
            "pico",
            "--action",
            "brief_ready",
            "--id",
            "T-001",
            "--detail",
            pico_brief["summary"][:160],
        ],
    )
    run_helper(
        board_py,
        [
            "event",
            "--workspace",
            workspace,
            "--agent",
            "dottie",
            "--action",
            "mocks_ready",
            "--id",
            "T-001",
            "--detail",
            dottie_mocks["layout_notes"][:160],
        ],
    )
    run_helper(
        board_py,
        [
            "handoff",
            "--workspace",
            workspace,
            "--id",
            "T-001",
            "--to",
            "kite",
            "--stage",
            "code",
            "--by",
            "neon",
            "--note",
            "Dispatched Pico brief + Dottie spec to Kite",
        ],
    )


phase("Build, Review & QA Loop (Kite -> Moss -> Fizz)")
kite = agent(
    f"You are Kite, Developer on NeonCrew working in workspace {workspace}.\n"
    f"Goal: {goal}\n"
    f"Execution mode: {preflight['agents']['kite']['execution_mode']}.\n"
    "Implement clean, minimal, well-tested changes directly in the workspace. "
    "Do NOT commit `.neon-crew/` files. Always run relevant tests after editing and report exact results.",
    role="Kite (Developer)",
    type_name="self",
    workspace="inherit",
    model=model,
)

kite_res = None
moss_res = None
fizz_res = None
current_task_id = "T-001"
pending_feedback = ""

for round_num in range(1, max_rounds + 1):
    kite_prompt = f"Round {round_num}/{max_rounds}: Complete task {current_task_id}."
    if round_num == 1 and mode == "full":
        kite_prompt += (
            f"\n\nPico Brief:\n{json.dumps(pico_brief, indent=2)}"
            f"\n\nDottie Spec:\n{json.dumps(dottie_mocks, indent=2)}"
        )
    if pending_feedback:
        kite_prompt += f"\n\nFix these blocking issues before re-review:\n{pending_feedback}"

    kite_res = await kite(kite_prompt, schema=KITE_SCHEMA)
    log(f"Kite round {round_num} changed:", kite_res["files_changed"])

    artifacts_arg = ",".join(kite_res["files_changed"][:10])
    if mode == "full":
        run_helper(
            board_py,
            [
                "handoff",
                "--workspace",
                workspace,
                "--id",
                current_task_id,
                "--to",
                "moss",
                "--stage",
                "review",
                "--status",
                "in_review",
                "--by",
                "kite",
                "--artifacts",
                artifacts_arg,
                "--note",
                kite_res["summary"][:160],
            ],
        )
        moss_res = await agent(
            f"You are Moss, Code Reviewer on NeonCrew. Workspace: {workspace}.\n"
            f"Toolchain: {preflight['agents']['moss']['execution_mode']}.\n"
            f"Review Kite's changes for goal '{goal}':\n{json.dumps(kite_res, indent=2)}\n"
            "Inspect git diff and changed files directly; do NOT push or merge PRs automatically. "
            "Report concrete blocking issues (if any), non-blocking suggestions, and approval status.",
            schema=MOSS_SCHEMA,
            role="Moss (Reviewer)",
            type_name="self",
            workspace="inherit",
            model=model,
        )
    else:
        moss_res = {"approved": True, "blocking_issues": [], "suggestions": [], "pr_ready": True}

    run_helper(
        board_py,
        [
            "handoff",
            "--workspace",
            workspace,
            "--id",
            current_task_id,
            "--to",
            "fizz",
            "--stage",
            "qa",
            "--status",
            "in_progress",
            "--by",
            "moss" if mode == "full" else "kite",
            "--note",
            "Ready for QA verification",
        ],
    )

    url_note = f"Target URL to verify: {target_url}." if target_url else "Run automated tests/CLI or Playwright checks relevant to the workspace."
    fizz_res = await agent(
        f"You are Fizz, QA Engineer on NeonCrew. Workspace: {workspace}.\n"
        f"Toolchain: {preflight['agents']['fizz']['execution_mode']}.\n"
        f"Verify goal '{goal}' and Kite's changes:\n{json.dumps(kite_res, indent=2)}\n"
        f"{url_note}\n"
        "Run real checks (Playwright/pytest/unit/integration tests) and report exact observed passes/failures.",
        schema=FIZZ_SCHEMA,
        role="Fizz (QA)",
        type_name="self",
        workspace="inherit",
        model=model,
    )

    blockers = []
    if not moss_res["approved"]:
        blockers.extend(f"[Moss] {b}" for b in moss_res["blocking_issues"])
    if not fizz_res["passed"]:
        blockers.extend(f"[Fizz] {f}" for f in fizz_res["failures"])

    if not blockers:
        if current_task_id != "T-001":
            run_helper(
                board_py,
                [
                    "complete",
                    "--workspace",
                    workspace,
                    "--id",
                    current_task_id,
                    "--by",
                    "fizz",
                    "--note",
                    "QA and review passed",
                ],
            )
            current_task_id = "T-001"
        break

    pending_feedback = "\n".join(blockers)
    log(f"Round {round_num} blockers:", pending_feedback)
    if round_num < max_rounds:
        from_agent = "fizz" if not fizz_res["passed"] else "moss"
        out = run_helper(
            board_py,
            [
                "bounce",
                "--workspace",
                workspace,
                "--from",
                from_agent,
                "--to",
                "kite",
                "--parent",
                current_task_id,
                "--title",
                f"Fix review/QA blockers (round {round_num})",
                "--evidence",
                pending_feedback[:240],
            ],
        )
        for token in out.split():
            if token.startswith("T-"):
                current_task_id = token
                break


zeph_res = None
inky_res = None

if mode == "full":
    phase("Deploy & Release Prep (Zeph + Inky)")
    run_helper(
        board_py,
        [
            "handoff",
            "--workspace",
            workspace,
            "--id",
            "T-001",
            "--to",
            "zeph",
            "--stage",
            "deploy",
            "--by",
            "fizz",
            "--note",
            f"Deploy check (allow_deploy={allow_deploy})",
        ],
    )
    zeph_res = await agent(
        f"You are Zeph, Deployment Manager on NeonCrew. Workspace: {workspace}.\n"
        f"Toolchain: {preflight['agents']['zeph']['execution_mode']}.\n"
        f"Live deploy authorized: {allow_deploy}.\n"
        "Verify or draft Skaffold / Cloud Deploy canary rollout configuration. "
        "CRITICAL: Unless live deploy is explicitly True, run in DRY-RUN/validation mode only and do NOT mutate cloud environments.",
        schema=ZEPH_SCHEMA,
        role="Zeph (Deploy)",
        type_name="self",
        workspace="inherit",
        model=model,
    )

    if moss_res["approved"] and fizz_res["passed"]:
        inky_res = await agent(
            f"You are Inky, Release Manager on NeonCrew. Workspace: {workspace}.\n"
            f"Toolchain: {preflight['agents']['inky']['execution_mode']}.\n"
            f"Live release/tag authorized: {allow_release}.\n"
            "Inspect conventional commits, suggest semantic version + changelog Markdown, and note `release-please` readiness. "
            "CRITICAL: Unless live release is explicitly True, do NOT create git tags, push branches, or publish GitHub releases.",
            schema=INKY_SCHEMA,
            role="Inky (Release)",
            type_name="self",
            workspace="inherit",
            model=model,
        )
        run_helper(
            board_py,
            [
                "event",
                "--workspace",
                workspace,
                "--agent",
                "inky",
                "--action",
                "release_prepared",
                "--id",
                "T-001",
                "--detail",
                f"version={inky_res['version_suggestion']}",
            ],
        )


phase("Monitoring & Hotfix Feedback (Echo)")
run_helper(
    board_py,
    [
        "handoff",
        "--workspace",
        workspace,
        "--id",
        "T-001",
        "--to",
        "echo",
        "--stage",
        "monitor",
        "--by",
        "zeph" if mode == "full" else "fizz",
        "--note",
        "Running latency/health & regression checks",
    ],
)
echo_prompt = (
    f"You are Echo, Monitoring Agent on NeonCrew. Workspace: {workspace}.\n"
    f"Toolchain: {preflight['agents']['echo']['execution_mode']}.\n"
    f"Target URL: {target_url or 'none (run local performance/health smoke probe)'}.\n"
    "Check Prometheus/promtool rules if present or run synthetic latency & error-rate probes. "
    "Set hotfix_required=true ONLY if there is an observed p95 latency regression, health-check failure, or runtime error."
)
echo_res = await agent(
    echo_prompt,
    schema=ECHO_SCHEMA,
    role="Echo (Monitor)",
    type_name="self",
    workspace="inherit",
    model=model,
)

if echo_res["hotfix_required"]:
    bounce_out = run_helper(
        board_py,
        [
            "bounce",
            "--workspace",
            workspace,
            "--from",
            "echo",
            "--to",
            "kite",
            "--parent",
            "T-001",
            "--title",
            "Echo monitoring hotfix",
            "--evidence",
            echo_res["hotfix_brief"][:240],
        ],
    )
    hotfix_id = "T-002"
    for token in bounce_out.split():
        if token.startswith("T-"):
            hotfix_id = token
            break

    hotfix_kite = await kite(
        f"URGENT Echo monitoring hotfix ({hotfix_id}):\n{echo_res['hotfix_brief']}",
        schema=KITE_SCHEMA,
    )
    hotfix_fizz = await agent(
        f"You are Fizz (QA). Re-verify Echo hotfix:\n{json.dumps(hotfix_kite, indent=2)}",
        schema=FIZZ_SCHEMA,
        role="Fizz (Hotfix QA)",
        type_name="self",
        workspace="inherit",
        model=model,
    )
    if hotfix_kite["tests_passed"] and hotfix_fizz["passed"]:
        run_helper(
            board_py,
            [
                "complete",
                "--workspace",
                workspace,
                "--id",
                hotfix_id,
                "--by",
                "fizz",
                "--note",
                "Echo hotfix verified",
            ],
        )

if (moss_res or {}).get("approved", True) and (fizz_res or {}).get("passed", False) and (
    not echo_res["hotfix_required"] or echo_res["healthy"]
):
    run_helper(
        board_py,
        [
            "complete",
            "--workspace",
            workspace,
            "--id",
            "T-001",
            "--by",
            "neon",
            "--note",
            "All active gates passed",
        ],
    )

del kite

phase("Summary")
board_status_md = run_helper(board_py, ["status", "--workspace", workspace])
log(board_status_md)
({
    "goal": goal,
    "mode": mode,
    "kite": kite_res,
    "moss": moss_res,
    "fizz": fizz_res,
    "zeph": zeph_res,
    "echo": echo_res,
    "inky": inky_res,
})
