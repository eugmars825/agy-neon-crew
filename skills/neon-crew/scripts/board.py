#!/usr/bin/env python3
"""Shared Kanban board and event log manager for the NeonCrew 8-agent skill."""

from __future__ import annotations

import argparse
import datetime
import json
import os
import sys
import tempfile
from pathlib import Path

ALL_AGENTS = ("pico", "dottie", "kite", "moss", "fizz", "zeph", "echo", "inky")
STARTER_AGENTS = ("kite", "fizz", "echo")
AGENT_ROLES = {
    "pico": "Researcher",
    "dottie": "Designer",
    "kite": "Developer",
    "moss": "Code Reviewer",
    "fizz": "QA Engineer",
    "zeph": "Deployment Manager",
    "echo": "Monitoring Agent",
    "inky": "Release Manager",
    "neon": "Orchestrator",
    "user": "User",
}
VALID_STATUSES = ("todo", "in_progress", "in_review", "blocked", "done")
VALID_STAGES = (
    "research",
    "design",
    "code",
    "review",
    "qa",
    "deploy",
    "monitor",
    "release",
    "hotfix",
)


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def utc_now() -> str:
    return datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0).isoformat()


def board_dir(workspace: Path) -> Path:
    return workspace.resolve() / ".neon-crew"


def board_json_path(workspace: Path) -> Path:
    return board_dir(workspace) / "board.json"


def board_md_path(workspace: Path) -> Path:
    return board_dir(workspace) / "BOARD.md"


def parse_csv(raw: str | None) -> list[str]:
    if not raw:
        return []
    return [item.strip() for item in raw.split(",") if item.strip()]


def load_board(workspace: Path) -> dict:
    path = board_json_path(workspace)
    if not path.is_file():
        raise FileNotFoundError(
            f"Shared board not initialized at {path}. Run `board.py init --workspace \"{workspace}\" --goal \"...\"` first."
        )
    return json.loads(path.read_text(encoding="utf-8"))


def save_board(workspace: Path, board: dict) -> None:
    bdir = board_dir(workspace)
    bdir.mkdir(parents=True, exist_ok=True)
    board["updated_at"] = utc_now()

    target = board_json_path(workspace)
    payload = json.dumps(board, indent=2, ensure_ascii=False) + "\n"
    fd, tmp_name = tempfile.mkstemp(prefix=".board_", suffix=".tmp", dir=str(bdir))
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(payload)
        os.replace(tmp_name, target)
    except Exception:
        if os.path.exists(tmp_name):
            os.unlink(tmp_name)
        raise

    board_md_path(workspace).write_text(render_markdown(board), encoding="utf-8")


def next_task_id(board: dict) -> str:
    max_num = 0
    for task in board.get("tasks", []):
        tid = str(task.get("id", ""))
        if tid.startswith("T-") and tid[2:].isdigit():
            max_num = max(max_num, int(tid[2:]))
    return f"T-{max_num + 1:03d}"


def find_task(board: dict, task_id: str) -> dict:
    for task in board.get("tasks", []):
        if task.get("id") == task_id:
            return task
    raise KeyError(f"Task '{task_id}' not found on board.")


def append_event(board: dict, agent: str, action: str, task_id: str = "", detail: str = "") -> None:
    board.setdefault("events", []).append(
        {
            "ts": utc_now(),
            "agent": agent,
            "action": action,
            "task_id": task_id,
            "detail": detail,
        }
    )


def render_markdown(board: dict) -> str:
    tasks = board.get("tasks", [])
    events = board.get("events", [])
    counts = {s: 0 for s in VALID_STATUSES}
    for task in tasks:
        st = task.get("status", "todo")
        counts[st] = counts.get(st, 0) + 1

    lines = [
        "# NeonCrew Shared Board",
        "",
        f"- **Goal**: {board.get('goal', '')}",
        f"- **Mode**: `{board.get('mode', 'starter')}` | **Active Agents**: {', '.join(f'`{a}`' for a in board.get('active_agents', []))}",
        f"- **Max Hotfix Rounds**: {board.get('max_hotfix_rounds', 2)} | **Updated**: `{board.get('updated_at', '')}`",
        f"- **Counts**: todo={counts['todo']}, in_progress={counts['in_progress']}, in_review={counts['in_review']}, blocked={counts['blocked']}, done={counts['done']}",
        "",
        "## Tasks",
        "",
        "| ID | Title | Owner | Stage | Status | Round | Parent | Artifacts / Notes |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    if not tasks:
        lines.append("| — | *(No tasks yet)* | — | — | — | — | — | — |")
    else:
        for t in tasks:
            extras = []
            if t.get("artifacts"):
                extras.append("artifacts: " + ", ".join(t["artifacts"]))
            if t.get("evidence"):
                extras.append("evidence: " + str(t["evidence"]))
            if t.get("notes"):
                extras.append(str(t["notes"][-1]))
            extra_str = "; ".join(extras).replace("|", "\\|").replace("\n", " ")
            title = str(t.get("title", "")).replace("|", "\\|")
            lines.append(
                f"| `{t['id']}` | {title} | `{t['owner']}` | `{t['stage']}` | `{t['status']}` | {t.get('round', 1)} | {t.get('parent_id') or '—'} | {extra_str or '—'} |"
            )

    lines.extend(
        [
            "",
            "## Event Log (Latest 20)",
            "",
            "| Timestamp | Agent | Action | Task | Detail |",
            "| :--- | :--- | :--- | :--- | :--- |",
        ]
    )
    if not events:
        lines.append("| — | — | — | — | *(No events yet)* |")
    else:
        for ev in events[-20:]:
            detail = str(ev.get("detail", "")).replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| `{ev['ts']}` | `{ev['agent']}` | `{ev['action']}` | {ev.get('task_id') or '—'} | {detail or '—'} |"
            )
    lines.append("")
    return "\n".join(lines)


def cmd_init(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    jpath = board_json_path(ws)
    if jpath.exists() and not args.force:
        board = load_board(ws)
        print(f"Existing board loaded at {jpath} (goal='{board['goal']}', tasks={len(board['tasks'])}). Pass --force to reset.")
        return 0

    active = list(STARTER_AGENTS if args.mode == "starter" else ALL_AGENTS)
    board = {
        "version": 1,
        "goal": args.goal,
        "mode": args.mode,
        "active_agents": active,
        "created_at": utc_now(),
        "updated_at": utc_now(),
        "max_hotfix_rounds": args.max_rounds,
        "tasks": [],
        "events": [],
    }
    append_event(board, "neon", "board_init", detail=f"mode={args.mode}; goal={args.goal}")
    save_board(ws, board)
    print(f"Initialized NeonCrew shared board at {board_dir(ws)} (mode={args.mode})")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    tid = args.id or next_task_id(board)
    if any(t.get("id") == tid for t in board["tasks"]):
        raise ValueError(f"Task ID '{tid}' already exists.")

    parent_round = 1
    if args.parent:
        parent = find_task(board, args.parent)
        parent_round = int(parent.get("round", 1))

    notes = [args.note] if args.note else []
    task = {
        "id": tid,
        "title": args.title,
        "owner": args.owner,
        "stage": args.stage,
        "status": args.status,
        "created_by": args.created_by,
        "handoff_from": args.handoff_from,
        "parent_id": args.parent,
        "round": parent_round,
        "artifacts": parse_csv(args.artifacts),
        "notes": notes,
        "evidence": args.evidence or "",
        "updated_at": utc_now(),
    }
    board["tasks"].append(task)
    append_event(
        board,
        args.created_by,
        "task_created",
        task_id=tid,
        detail=f"owner={args.owner}, stage={args.stage}, title={args.title}",
    )
    save_board(ws, board)
    print(f"Added {tid}: '{args.title}' -> {args.owner} ({args.stage}/{args.status})")
    return 0


def cmd_handoff(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    task = find_task(board, args.id)
    prev_owner = task["owner"]
    prev_stage = task["stage"]
    task["handoff_from"] = args.by or prev_owner
    task["owner"] = args.to
    task["stage"] = args.stage
    task["status"] = args.status
    task["updated_at"] = utc_now()
    for art in parse_csv(args.artifacts):
        if art not in task["artifacts"]:
            task["artifacts"].append(art)
    if args.note:
        task["notes"].append(f"[{args.by or prev_owner} -> {args.to}] {args.note}")

    append_event(
        board,
        args.by or prev_owner,
        "handoff",
        task_id=task["id"],
        detail=f"{prev_owner}({prev_stage}) -> {args.to}({args.stage})" + (f": {args.note}" if args.note else ""),
    )
    save_board(ws, board)
    print(f"Handed off {task['id']}: {prev_owner} -> {args.to} ({args.stage}/{args.status})")
    return 0


def cmd_bounce(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    parent = find_task(board, args.parent)
    next_round = int(parent.get("round", 1)) + 1
    max_rounds = int(board.get("max_hotfix_rounds", 2))

    parent["status"] = "blocked"
    parent["updated_at"] = utc_now()
    parent["notes"].append(f"[bounce from {args.by_agent}] {args.evidence}")

    tid = args.id or next_task_id(board)
    hotfix_task = {
        "id": tid,
        "title": args.title,
        "owner": args.to,
        "stage": args.stage,
        "status": "todo",
        "created_by": args.by_agent,
        "handoff_from": args.by_agent,
        "parent_id": parent["id"],
        "round": next_round,
        "artifacts": parse_csv(args.artifacts),
        "notes": [f"Bounce round {next_round}/{max_rounds}: {args.evidence}"],
        "evidence": args.evidence,
        "updated_at": utc_now(),
    }
    board["tasks"].append(hotfix_task)
    append_event(
        board,
        args.by_agent,
        "bounce",
        task_id=tid,
        detail=f"parent={parent['id']} -> {args.to} (round {next_round}/{max_rounds}): {args.evidence}",
    )
    save_board(ws, board)
    if next_round > max_rounds:
        print(
            f"WARNING: Bounce {tid} exceeds max_hotfix_rounds ({next_round} > {max_rounds}). Escalation recommended.",
            file=sys.stderr,
        )
    print(f"Bounced {parent['id']} -> {tid} ({args.to}, round {next_round}/{max_rounds})")
    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    task = find_task(board, args.id)
    task["status"] = "done"
    task["updated_at"] = utc_now()
    for art in parse_csv(args.artifacts):
        if art not in task["artifacts"]:
            task["artifacts"].append(art)
    if args.note:
        task["notes"].append(f"[done by {args.by}] {args.note}")
    append_event(
        board,
        args.by,
        "complete",
        task_id=task["id"],
        detail=args.note or f"completed by {args.by}",
    )
    save_board(ws, board)
    print(f"Completed {task['id']} (by {args.by})")
    return 0


def cmd_event(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    append_event(board, args.agent, args.action, task_id=args.id or "", detail=args.detail or "")
    save_board(ws, board)
    print(f"Logged event: {args.agent} · {args.action}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    if args.json:
        print(json.dumps(board, indent=2, ensure_ascii=False))
        return 0
    print(render_markdown(board))
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    ws = Path(args.workspace).resolve()
    board = load_board(ws)
    save_board(ws, board)
    print(f"Rendered {board_md_path(ws)}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage the NeonCrew shared board (.neon-crew/board.json).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize a shared board in a workspace.")
    p_init.add_argument("--workspace", default=".")
    p_init.add_argument("--goal", required=True)
    p_init.add_argument("--mode", choices=("starter", "full"), default="starter")
    p_init.add_argument("--max-rounds", type=int, default=2)
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_add = sub.add_parser("add", help="Add a task to the board.")
    p_add.add_argument("--workspace", default=".")
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--owner", required=True, choices=ALL_AGENTS)
    p_add.add_argument("--stage", required=True, choices=VALID_STAGES)
    p_add.add_argument("--id", default="")
    p_add.add_argument("--status", default="todo", choices=VALID_STATUSES)
    p_add.add_argument("--from", dest="handoff_from", default="neon")
    p_add.add_argument("--by", dest="created_by", default="neon")
    p_add.add_argument("--parent", default="")
    p_add.add_argument("--artifacts", default="")
    p_add.add_argument("--note", default="")
    p_add.add_argument("--evidence", default="")
    p_add.set_defaults(func=cmd_add)

    p_handoff = sub.add_parser("handoff", help="Hand off a task to another agent.")
    p_handoff.add_argument("--workspace", default=".")
    p_handoff.add_argument("--id", required=True)
    p_handoff.add_argument("--to", required=True, choices=ALL_AGENTS)
    p_handoff.add_argument("--stage", required=True, choices=VALID_STAGES)
    p_handoff.add_argument("--status", default="in_progress", choices=VALID_STATUSES)
    p_handoff.add_argument("--by", default="")
    p_handoff.add_argument("--artifacts", default="")
    p_handoff.add_argument("--note", default="")
    p_handoff.set_defaults(func=cmd_handoff)

    p_bounce = sub.add_parser("bounce", help="Bounce a bug/latency issue back to developer.")
    p_bounce.add_argument("--workspace", default=".")
    p_bounce.add_argument("--from", dest="by_agent", required=True, choices=ALL_AGENTS)
    p_bounce.add_argument("--to", default="kite", choices=ALL_AGENTS)
    p_bounce.add_argument("--parent", required=True)
    p_bounce.add_argument("--title", required=True)
    p_bounce.add_argument("--evidence", required=True)
    p_bounce.add_argument("--stage", default="hotfix", choices=VALID_STAGES)
    p_bounce.add_argument("--id", default="")
    p_bounce.add_argument("--artifacts", default="")
    p_bounce.set_defaults(func=cmd_bounce)

    p_done = sub.add_parser("complete", help="Mark a task done.")
    p_done.add_argument("--workspace", default=".")
    p_done.add_argument("--id", required=True)
    p_done.add_argument("--by", required=True)
    p_done.add_argument("--note", default="")
    p_done.add_argument("--artifacts", default="")
    p_done.set_defaults(func=cmd_complete)

    p_ev = sub.add_parser("event", help="Append an event log entry.")
    p_ev.add_argument("--workspace", default=".")
    p_ev.add_argument("--agent", required=True)
    p_ev.add_argument("--action", required=True)
    p_ev.add_argument("--id", default="")
    p_ev.add_argument("--detail", default="")
    p_ev.set_defaults(func=cmd_event)

    p_st = sub.add_parser("status", help="Show board status.")
    p_st.add_argument("--workspace", default=".")
    p_st.add_argument("--json", action="store_true")
    p_st.set_defaults(func=cmd_status)

    p_rd = sub.add_parser("render", help="Re-render BOARD.md from board.json.")
    p_rd.add_argument("--workspace", default=".")
    p_rd.set_defaults(func=cmd_render)

    return parser


def main() -> int:
    configure_utf8_stdio()
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
