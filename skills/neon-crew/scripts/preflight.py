#!/usr/bin/env python3
"""Preflight tool and fallback detector for the NeonCrew 8-agent skill."""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path

STARTER_AGENTS = ("kite", "fizz", "echo")
FULL_AGENTS = ("pico", "dottie", "kite", "moss", "fizz", "zeph", "echo", "inky")


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8", errors="replace")
            except OSError:
                pass


def find_executable(
    names: tuple[str, ...],
    extra_windows_paths: tuple[str, ...] = (),
) -> str | None:
    """Find an executable on PATH or in standard Windows install locations."""
    for name in names:
        hit = shutil.which(name)
        if hit:
            return hit

    if os.name == "nt":
        for raw in extra_windows_paths:
            expanded = os.path.expandvars(os.path.expanduser(raw))
            if Path(expanded).is_file():
                return expanded
    return None


def _resolve_runnable_for_version(cmd_path: str) -> list[str]:
    """Return a subprocess argv list safe for Windows shims (.cmd/.ps1)."""
    p = Path(cmd_path)
    suffix = p.suffix.lower()
    if os.name == "nt" and suffix == ".ps1":
        for alt_ext in (".exe", ".cmd", ".bat"):
            alt = p.with_suffix(alt_ext)
            if alt.is_file():
                cmd_path = str(alt)
                suffix = alt_ext
                break
        else:
            return ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(p)]
    if os.name == "nt" and suffix in {".cmd", ".bat"}:
        return ["cmd", "/c", cmd_path]
    return [cmd_path]


def detect_version(cmd_path: str | None, args: tuple[str, ...] = ("--version",)) -> str | None:
    """Run a quick version probe with a 3-second timeout."""
    if not cmd_path:
        return None
    argv = _resolve_runnable_for_version(cmd_path) + list(args)
    try:
        proc = subprocess.run(
            argv,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=3,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None

    output = (proc.stdout or "") + "\n" + (proc.stderr or "")
    for line in output.splitlines():
        cleaned = line.strip()
        if cleaned:
            return cleaned[:100]
    return None


def read_package_json_deps(workspace: Path) -> set[str]:
    pkg_file = workspace / "package.json"
    if not pkg_file.is_file():
        return set()
    try:
        data = json.loads(pkg_file.read_text(encoding="utf-8", errors="replace"))
    except (OSError, json.JSONDecodeError):
        return set()

    deps: set[str] = set()
    for section in ("dependencies", "devDependencies", "peerDependencies", "optionalDependencies"):
        block = data.get(section)
        if isinstance(block, dict):
            deps.update(str(k) for k in block.keys())
    return deps


def has_python_module(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def detect_environment(workspace: Path) -> dict[str, object]:
    deps = read_package_json_deps(workspace)
    ux_skill = Path.home() / ".gemini" / "config" / "skills" / "ux-designer" / "SKILL.md"

    gemini_bin = find_executable(
        ("gemini", "gemini.cmd", "gemini.exe"),
        (
            r"%APPDATA%\npm\gemini.cmd",
            r"%LOCALAPPDATA%\Programs\gemini\gemini.exe",
        ),
    )
    gh_bin = find_executable(
        ("gh", "gh.exe"),
        (
            r"C:\Program Files\GitHub CLI\gh.exe",
            r"C:\Program Files (x86)\GitHub CLI\gh.exe",
            r"%LOCALAPPDATA%\Programs\GitHub CLI\gh.exe",
        ),
    )
    gcloud_bin = find_executable(
        ("gcloud", "gcloud.cmd", "gcloud.exe", "gcloud.ps1"),
        (
            r"%LOCALAPPDATA%\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
            r"%LOCALAPPDATA%\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.ps1",
            r"C:\Program Files (x86)\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
            r"C:\Program Files\Google\Cloud SDK\google-cloud-sdk\bin\gcloud.cmd",
        ),
    )
    playwright_bin = find_executable(
        ("playwright", "playwright.exe", "playwright.cmd"),
        (
            r"%LOCALAPPDATA%\Programs\Python\Python312\Scripts\playwright.exe",
            r"%APPDATA%\npm\playwright.cmd",
        ),
    )
    skaffold_bin = find_executable(
        ("skaffold", "skaffold.exe"),
        (r"%LOCALAPPDATA%\Microsoft\WinGet\Links\skaffold.exe",),
    )
    prometheus_bin = find_executable(
        ("prometheus", "prometheus.exe"),
        (r"C:\Program Files\Prometheus\prometheus.exe",),
    )
    promtool_bin = find_executable(
        ("promtool", "promtool.exe"),
        (r"C:\Program Files\Prometheus\promtool.exe",),
    )
    release_please_bin = find_executable(
        ("release-please", "release-please.cmd"),
        (r"%APPDATA%\npm\release-please.cmd",),
    )
    docker_bin = find_executable(
        ("docker", "docker.exe"),
        (r"C:\Program Files\Docker\Docker\resources\bin\docker.exe",),
    )
    kubectl_bin = find_executable(
        ("kubectl", "kubectl.exe"),
        (r"%LOCALAPPDATA%\Microsoft\WinGet\Links\kubectl.exe",),
    )
    git_bin = find_executable(("git", "git.exe"), (r"C:\Program Files\Git\cmd\git.exe",))
    node_bin = find_executable(("node", "node.exe"))
    npx_bin = find_executable(("npx", "npx.cmd", "npx.ps1"))
    python_bin = find_executable(("python", "python3", "python.exe")) or sys.executable
    uv_bin = find_executable(("uv", "uv.exe"))

    pw_py = has_python_module("playwright")
    pw_npm = "@playwright/test" in deps or "playwright" in deps
    material_npm = "@material/web" in deps or "@material/material-color-utilities" in deps
    prom_url = os.environ.get("PROMETHEUS_URL", "").strip()

    agents = {
        "pico": {
            "name": "Pico",
            "role": "Researcher",
            "repo": "google-gemini/cookbook (post: Google Gemini CLI)",
            "cli": "gemini",
            "status": "native_cli" if gemini_bin else "ready_fallback",
            "detected": (
                f"gemini ({detect_version(gemini_bin) or gemini_bin})"
                if gemini_bin
                else "Antigravity research + search_web + context7 + gemini-api-dev"
            ),
            "execution_mode": (
                "Native Gemini CLI + Antigravity search_web/context7"
                if gemini_bin
                else "Antigravity research subagent + search_web + context7 + gemini-api-dev"
            ),
            "optional_install": "npm i -g @google/gemini-cli",
        },
        "dottie": {
            "name": "Dottie",
            "role": "Designer",
            "repo": "material-components/material-web",
            "cli": "@material/web",
            "status": "native_cli" if material_npm else "ready_fallback",
            "detected": (
                "@material/web in package.json"
                if material_npm
                else (
                    "ux-designer skill + node"
                    if ux_skill.is_file() and node_bin
                    else ("ux-designer skill" if ux_skill.is_file() else "Built-in Material 3 Web specs")
                )
            ),
            "execution_mode": (
                "Workspace @material/web + ux-designer skill"
                if material_npm
                else "Material 3 Web specs + ux-designer skill + antislop-ui"
            ),
            "optional_install": "npm install @material/web",
        },
        "kite": {
            "name": "Kite",
            "role": "Developer",
            "repo": "google-gemini/gemini-cli",
            "cli": "gemini",
            "status": "native_cli" if gemini_bin else "ready_fallback",
            "detected": (
                f"gemini ({detect_version(gemini_bin) or gemini_bin})"
                if gemini_bin
                else ", ".join(
                    label
                    for label, val in (
                        ("python", python_bin),
                        ("node", node_bin),
                        ("uv", uv_bin),
                        ("git", git_bin),
                    )
                    if val
                )
                or "Antigravity native editor"
            ),
            "execution_mode": (
                "Native Gemini CLI + Antigravity coding tools"
                if gemini_bin
                else "Antigravity edit/write/run tools + local python/node/uv/git"
            ),
            "optional_install": "npm i -g @google/gemini-cli",
        },
        "moss": {
            "name": "Moss",
            "role": "Code Reviewer",
            "repo": "cli/cli (gh CLI)",
            "cli": "gh",
            "status": "native_cli" if gh_bin else "ready_fallback",
            "detected": (
                f"gh ({detect_version(gh_bin) or gh_bin})"
                if gh_bin
                else ("git diff only (gh missing)" if git_bin else "Checklist review")
            ),
            "execution_mode": (
                "Native gh CLI PR/workflow review + git diff"
                if gh_bin
                else "git diff + structured PR review checklist"
            ),
            "optional_install": "winget install GitHub.cli  # or: brew install gh",
        },
        "fizz": {
            "name": "Fizz",
            "role": "QA Engineer",
            "repo": "microsoft/playwright",
            "cli": "playwright",
            "status": "native_cli" if (playwright_bin or pw_py or pw_npm) else "ready_fallback",
            "detected": (
                f"playwright ({detect_version(playwright_bin) or ('python module' if pw_py else 'npm @playwright/test')})"
                if (playwright_bin or pw_py or pw_npm)
                else "Antigravity browser subagent + chrome-devtools"
            ),
            "execution_mode": (
                "Native Playwright browser tests + Antigravity browser subagent"
                if (playwright_bin or pw_py or pw_npm)
                else "Antigravity browser subagent + chrome-devtools MCP"
            ),
            "optional_install": "npm init playwright@latest  # or: pip install playwright",
        },
        "zeph": {
            "name": "Zeph",
            "role": "Deployment Manager",
            "repo": "GoogleContainerTools/skaffold (post: Google Cloud Deploy)",
            "cli": "skaffold",
            "status": (
                "native_cli"
                if skaffold_bin
                else ("partial_native" if gcloud_bin else "ready_fallback")
            ),
            "detected": (
                f"skaffold ({detect_version(skaffold_bin, ('version',)) or skaffold_bin})"
                if skaffold_bin
                else (
                    f"gcloud ({detect_version(gcloud_bin) or gcloud_bin})"
                    + (f", docker" if docker_bin else "")
                    if gcloud_bin
                    else ("docker/kubectl only" if (docker_bin or kubectl_bin) else "Manifest dry-run")
                )
            ),
            "execution_mode": (
                "Native Skaffold / Cloud Deploy canary pipeline (dry-run default)"
                if skaffold_bin
                else (
                    "gcloud deploy + skaffold/clouddeploy YAML prep (dry-run default)"
                    if gcloud_bin
                    else "Canary rollout plan + skaffold.yaml/clouddeploy.yaml generation"
                )
            ),
            "optional_install": "winget install Google.Skaffold  # or: brew install skaffold",
        },
        "echo": {
            "name": "Echo",
            "role": "Monitoring Agent",
            "repo": "prometheus/prometheus",
            "cli": "prometheus",
            "status": (
                "native_cli"
                if (prometheus_bin or promtool_bin or prom_url)
                else "ready_fallback"
            ),
            "detected": (
                f"prometheus/promtool ({detect_version(promtool_bin or prometheus_bin, ('--version',)) or prom_url})"
                if (prometheus_bin or promtool_bin or prom_url)
                else "Synthetic Python/Playwright p95 & health probes"
            ),
            "execution_mode": (
                "Native Prometheus / promtool checks + PromQL alerts"
                if (prometheus_bin or promtool_bin or prom_url)
                else "prometheus.yml/alert rules + synthetic latency/health probes"
            ),
            "optional_install": "docker run -p 9090:9090 prom/prometheus",
        },
        "inky": {
            "name": "Inky",
            "role": "Release Manager",
            "repo": "googleapis/release-please",
            "cli": "release-please",
            "status": "native_cli" if release_please_bin else "ready_fallback",
            "detected": (
                f"release-please ({detect_version(release_please_bin) or release_please_bin})"
                if release_please_bin
                else (
                    f"git + gh ({detect_version(gh_bin) or 'gh'})"
                    if gh_bin and git_bin
                    else ("git log only" if git_bin else "Changelog template")
                )
            ),
            "execution_mode": (
                "Native release-please CLI + PR/release workflow"
                if release_please_bin
                else "Conventional-commit audit + release-please config + gh release draft"
            ),
            "optional_install": "npm i -g release-please",
        },
    }

    return {
        "platform": platform.system(),
        "workspace": str(workspace),
        "tools": {
            "gemini": gemini_bin,
            "gh": gh_bin,
            "gcloud": gcloud_bin,
            "playwright": playwright_bin or ("python-module" if pw_py else ("npm" if pw_npm else None)),
            "skaffold": skaffold_bin,
            "prometheus": prometheus_bin,
            "promtool": promtool_bin,
            "release_please": release_please_bin,
            "docker": docker_bin,
            "kubectl": kubectl_bin,
            "git": git_bin,
            "node": node_bin,
            "npx": npx_bin,
            "python": python_bin,
            "uv": uv_bin,
            "ux_designer_skill": str(ux_skill) if ux_skill.is_file() else None,
        },
        "agents": agents,
    }


def render_markdown(report: dict[str, object], mode: str, show_install: bool) -> str:
    agents = report["agents"]
    keys = STARTER_AGENTS if mode == "starter" else FULL_AGENTS
    lines = [
        f"NeonCrew Preflight ({report['platform']} | mode={mode} | workspace={report['workspace']})",
        "",
    ]
    if show_install:
        lines.append("| Agent | Role | Primary Repo | Status | Detected | Execution Mode | Optional Install |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
    else:
        lines.append("| Agent | Role | Primary Repo | Status | Detected | Execution Mode |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- |")

    for key in keys:
        a = agents[key]
        status_label = {
            "native_cli": "READY (Native)",
            "partial_native": "READY (Partial Native)",
            "ready_fallback": "READY (Fallback)",
        }.get(a["status"], a["status"])
        if show_install:
            install_cell = (
                f"`{a['optional_install']}`" if a["status"] != "native_cli" else "Installed"
            )
            lines.append(
                f"| **{a['name']}** | {a['role']} | `{a['repo']}` | {status_label} | {a['detected']} | {a['execution_mode']} | {install_cell} |"
            )
        else:
            lines.append(
                f"| **{a['name']}** | {a['role']} | `{a['repo']}` | {status_label} | {a['detected']} | {a['execution_mode']} |"
            )
    return "\n".join(lines)


def main() -> int:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Check NeonCrew 8-agent CLIs and fallback readiness.")
    parser.add_argument("--workspace", default=".", help="Target project workspace directory.")
    parser.add_argument("--mode", choices=("starter", "full"), default="full", help="Starter 3 or Full 8.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON output.")
    parser.add_argument("--show-install", action="store_true", help="Include optional install commands.")
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    report = detect_environment(workspace)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(render_markdown(report, args.mode, args.show_install))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
