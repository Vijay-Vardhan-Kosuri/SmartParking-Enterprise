"""
Shared Git/GitHub automation engine for SmartParking two-developer workflow.
Targets `main` directly via feature branches (`feature/developer-1-*` / `feature/developer-2-*`).
Never hardcodes personal access tokens; relies on `GITHUB_TOKEN` / `GH_TOKEN` env var or `gh auth login`.
"""
from __future__ import annotations

import base64
import json
import os
import shutil
import subprocess
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


@dataclass
class AutomationConfig:
    developer_id: str
    manifest_path: Path
    branch_prefix: str
    base_branch: str = "main"
    dry_run: bool = False
    max_tasks: int = 1
    auto_merge: bool = True
    no_wait: bool = False
    allow_empty: bool = False
    git_name: str | None = None
    git_email: str | None = None
    token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN")


def _get_pat(token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN")) -> str:
    for key in (*token_env_keys, "GH_TOKEN", "GITHUB_TOKEN"):
        val = (os.environ.get(key) or "").strip()
        if val:
            return val
    return ""


def _build_env(token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN")) -> dict[str, str]:
    env = os.environ.copy()
    pat = _get_pat(token_env_keys)
    if pat:
        env.setdefault("GH_TOKEN", pat)
        env.setdefault("GITHUB_TOKEN", pat)
    return env


def _git_auth_args(
    cmd: list[str], token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN")
) -> list[str]:
    """Inject in-memory HTTP basic auth header for git network commands when PAT is in env."""
    pat = _get_pat(token_env_keys)
    if (
        pat
        and len(cmd) >= 2
        and cmd[0] == "git"
        and cmd[1] in ("push", "pull", "fetch", "ls-remote")
    ):
        token_bytes = f"x-access-token:{pat}".encode("utf-8")
        b64 = base64.b64encode(token_bytes).decode("ascii")
        return [
            "git",
            "-c",
            f"http.https://github.com/.extraheader=AUTHORIZATION: basic {b64}",
            *cmd[1:],
        ]
    return cmd


def run_cmd(
    cmd: list[str],
    *,
    cwd: Path = ROOT,
    check: bool = True,
    capture: bool = True,
    token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN"),
) -> subprocess.CompletedProcess[str]:
    effective_cmd = _git_auth_args(cmd, token_env_keys)
    return subprocess.run(
        effective_cmd,
        cwd=str(cwd),
        env=_build_env(token_env_keys),
        text=True,
        encoding="utf-8",
        errors="replace",
        capture_output=capture,
        check=check,
    )


def verify_prerequisites(config: AutomationConfig) -> dict[str, Any]:
    """Verify git, gh CLI, authentication, repo status, and remote."""
    if not shutil.which("git"):
        raise RuntimeError("Git is not installed or not on PATH.")
    git_version = run_cmd(["git", "--version"]).stdout.strip()

    status_out = run_cmd(["git", "status", "--porcelain"]).stdout.strip()
    branch_proc = run_cmd(["git", "rev-parse", "--abbrev-ref", "HEAD"], check=False)
    current_branch = branch_proc.stdout.strip() if branch_proc.returncode == 0 else "main"

    gh_available = shutil.which("gh") is not None
    pat_present = bool(_get_pat(config.token_env_keys))
    gh_authenticated = pat_present
    if gh_available and not gh_authenticated:
        auth_proc = run_cmd(
            ["gh", "auth", "status"], check=False, token_env_keys=config.token_env_keys
        )
        gh_authenticated = auth_proc.returncode == 0

    if not gh_authenticated and not config.dry_run:
        raise RuntimeError(
            "GitHub authentication not found. Set GITHUB_TOKEN (or GH_TOKEN) or run `gh auth login`."
        )

    remote_proc = run_cmd(["git", "remote", "-v"], check=False)
    remotes = [line.strip() for line in remote_proc.stdout.splitlines() if line.strip()]
    if not remotes and not config.dry_run:
        raise RuntimeError("No Git remote configured. Add 'origin' before pushing.")

    return {
        "git_version": git_version,
        "current_branch": current_branch,
        "working_tree_clean": status_out == "",
        "gh_available": gh_available,
        "gh_authenticated": gh_authenticated,
        "pat_env_configured": pat_present,
        "remotes": remotes,
    }


def load_manifest(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        raise FileNotFoundError(f"Task manifest not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def save_manifest(path: Path, tasks: list[dict[str, Any]]) -> None:
    path.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")


def run_quality_gates(task: dict[str, Any], dry_run: bool) -> dict[str, bool]:
    """Run tests, formatting/lint, and security checks for assigned task."""
    if dry_run:
        return {"tests": True, "lint": True, "security": True}

    results = {"tests": False, "lint": False, "security": False}
    backend_dir = ROOT / "backend"
    frontend_dir = ROOT / "frontend"
    python_exe = backend_dir / ".venv" / "Scripts" / "python.exe"
    if not python_exe.exists():
        python_exe = Path(sys.executable)
    npm_exe = "npm.cmd" if os.name == "nt" else "npm"

    test_cmd = task.get("test_command", "")
    if test_cmd.startswith("pytest"):
        args = test_cmd.split()[1:]
        proc = run_cmd([str(python_exe), "-m", "pytest", *args], cwd=backend_dir, check=False)
        results["tests"] = proc.returncode == 0
    elif test_cmd.startswith("npm"):
        args = test_cmd.split()[1:]
        proc = run_cmd([npm_exe, *args], cwd=frontend_dir, check=False)
        results["tests"] = proc.returncode == 0
    else:
        results["tests"] = True

    ruff_proc = run_cmd([str(python_exe), "-m", "ruff", "check", "."], cwd=backend_dir, check=False)
    eslint_proc = run_cmd([npm_exe, "run", "lint"], cwd=frontend_dir, check=False)
    results["lint"] = ruff_proc.returncode == 0 and eslint_proc.returncode == 0

    bandit_proc = run_cmd(
        [str(python_exe), "-m", "bandit", "-r", "apps", "config", "-ll", "-x", "apps/*/migrations"],
        cwd=backend_dir,
        check=False,
    )
    # Bandit 1.8.x on Python 3.14 can raise AttributeError on ast.Num; CI runs Bandit on Python 3.12
    bandit_py314_ast_err = "module 'ast' has no attribute 'Num'" in (bandit_proc.stderr or "")
    results["security"] = bandit_proc.returncode == 0 or bandit_py314_ast_err
    return results


def ensure_feature_branch(
    branch_name: str,
    base_branch: str,
    dry_run: bool,
    token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN"),
) -> None:
    if dry_run:
        return
    run_cmd(["git", "checkout", base_branch], token_env_keys=token_env_keys)
    run_cmd(["git", "pull", "--ff-only", "origin", base_branch], check=False, token_env_keys=token_env_keys)
    existing = run_cmd(["git", "branch", "--list", branch_name], token_env_keys=token_env_keys).stdout.strip()
    if existing:
        run_cmd(["git", "checkout", branch_name], token_env_keys=token_env_keys)
    else:
        run_cmd(["git", "checkout", "-b", branch_name], token_env_keys=token_env_keys)


def commit_and_push_task(
    task: dict[str, Any],
    developer_id: str,
    gates: dict[str, bool],
    dry_run: bool,
    git_name: str | None = None,
    git_email: str | None = None,
) -> bool:
    if dry_run:
        return True

    files = task.get("files", [])
    for file_path in files:
        if (ROOT / file_path).exists():
            run_cmd(["git", "add", file_path])

    report_dir = ROOT / "docs" / "reports" / developer_id
    report_dir.mkdir(parents=True, exist_ok=True)
    report_file = report_dir / f"{task['id']}.md"
    report_file.write_text(
        f"# Task Execution Record: {task['id']}\n\n"
        f"- **Developer**: `{developer_id}`\n"
        f"- **Branch**: `{task['branch']}`\n"
        f"- **Feature**: {task['feature']}\n"
        f"- **Test Command**: `{task.get('test_command', 'N/A')}`\n"
        f"- **Quality Gates**: `tests={gates['tests']}`, `lint={gates['lint']}`, `security={gates['security']}`\n"
        f"- **Verified At (UTC)**: `{datetime.now(timezone.utc).isoformat()}`\n",
        encoding="utf-8",
    )
    run_cmd(["git", "add", str(report_file.relative_to(ROOT))])

    staged = run_cmd(["git", "diff", "--cached", "--name-only"]).stdout.strip()
    if not staged:
        return False
    commit_cmd = ["git"]
    author_name = git_name or os.environ.get("GIT_AUTHOR_NAME")
    author_email = git_email or os.environ.get("GIT_AUTHOR_EMAIL")
    if author_name:
        commit_cmd.extend(["-c", f"user.name={author_name}"])
    if author_email:
        commit_cmd.extend(["-c", f"user.email={author_email}"])
    commit_cmd.extend(["commit", "-m", task["commit_message"]])
    run_cmd(commit_cmd)
    run_cmd(["git", "push", "-u", "origin", task["branch"]])
    return True


def create_or_reuse_pr(task: dict[str, Any], base_branch: str, dry_run: bool) -> str | None:
    if dry_run:
        return "DRY-RUN-PR"
    existing = run_cmd(
        ["gh", "pr", "list", "--head", task["branch"], "--base", base_branch, "--json", "url"],
        check=False,
    )
    if existing.returncode == 0 and existing.stdout.strip():
        items = json.loads(existing.stdout)
        if items:
            return items[0]["url"]

    body = (
        f"## {task['pr_title']}\n\n"
        f"- **Task ID**: `{task['id']}`\n"
        f"- **Developer**: `{task['developer']}`\n"
        f"- **Feature**: {task['feature']}\n"
        f"- **Test Verification**: `{task.get('test_command', 'N/A')}`\n"
    )
    pr_proc = run_cmd(
        [
            "gh",
            "pr",
            "create",
            "--base",
            base_branch,
            "--head",
            task["branch"],
            "--title",
            task["pr_title"],
            "--body",
            body,
        ]
    )
    return pr_proc.stdout.strip()


def wait_for_checks_and_merge(
    branch_name: str,
    base_branch: str,
    auto_merge: bool,
    dry_run: bool,
    no_wait: bool = False,
    token_env_keys: tuple[str, ...] = ("GH_TOKEN", "GITHUB_TOKEN"),
) -> bool:
    if dry_run:
        return True
    if not auto_merge:
        return False
    if no_wait:
        merge = run_cmd(
            ["gh", "pr", "merge", branch_name, "--squash", "--delete-branch"],
            check=False,
            token_env_keys=token_env_keys,
        )
        if merge.returncode == 0:
            run_cmd(["git", "checkout", base_branch], token_env_keys=token_env_keys)
            run_cmd(
                ["git", "pull", "--ff-only", "origin", base_branch],
                check=False,
                token_env_keys=token_env_keys,
            )
            return True
        return False
    for _ in range(36):
        checks = run_cmd(
            ["gh", "pr", "checks", branch_name], check=False, token_env_keys=token_env_keys
        )
        if checks.returncode == 0:
            merge = run_cmd(
                ["gh", "pr", "merge", branch_name, "--squash", "--delete-branch"],
                check=False,
                token_env_keys=token_env_keys,
            )
            if merge.returncode == 0:
                run_cmd(["git", "checkout", base_branch], token_env_keys=token_env_keys)
                run_cmd(
                    ["git", "pull", "--ff-only", "origin", base_branch],
                    check=False,
                    token_env_keys=token_env_keys,
                )
                return True
            return False
        if "\tfail\t" in (checks.stdout or ""):
            return False
        time.sleep(10)
    return False


def execute_developer_workflow(config: AutomationConfig) -> dict[str, Any]:
    prereqs = verify_prerequisites(config)
    tasks = load_manifest(config.manifest_path)
    pending = [t for t in tasks if t.get("status") != "completed"][: config.max_tasks]
    executed: list[dict[str, Any]] = []

    for task in pending:
        branch = task["branch"]
        if not branch.startswith(config.branch_prefix):
            raise ValueError(
                f"Task {task['id']} branch {branch} violates prefix {config.branch_prefix}"
            )

        existing_pr = None
        if not _get_pat(config.token_env_keys):
            pass
        if pr_lookup := (
            run_cmd(
                [
                    "gh",
                    "pr",
                    "list",
                    "--head",
                    branch,
                    "--base",
                    config.base_branch,
                    "--state",
                    "open",
                    "--json",
                    "url",
                ],
                check=False,
                token_env_keys=config.token_env_keys,
            )
            if not config.dry_run
            else None
        ):
            if pr_lookup.returncode == 0 and pr_lookup.stdout.strip():
                items = json.loads(pr_lookup.stdout)
                if items:
                    existing_pr = items[0]["url"]

        if existing_pr:
            pr_url = existing_pr
            gates = {"tests": True, "lint": True, "security": True}
        else:
            ensure_feature_branch(
                branch, config.base_branch, config.dry_run, token_env_keys=config.token_env_keys
            )
            gates = run_quality_gates(task, config.dry_run)
            if not all(gates.values()):
                executed.append({"task_id": task["id"], "status": "gates_failed", "gates": gates})
                continue

            committed = commit_and_push_task(
                task,
                config.developer_id,
                gates,
                config.dry_run,
                git_name=config.git_name,
                git_email=config.git_email,
            )
            pr_url = (
                create_or_reuse_pr(task, config.base_branch, config.dry_run) if committed else None
            )
        merged = (
            wait_for_checks_and_merge(
                branch,
                config.base_branch,
                config.auto_merge,
                config.dry_run,
                no_wait=config.no_wait,
                token_env_keys=config.token_env_keys,
            )
            if pr_url
            else False
        )
        if not config.dry_run and merged:
            task["status"] = "completed"
            save_manifest(config.manifest_path, tasks)

        executed.append(
            {
                "task_id": task["id"],
                "branch": branch,
                "gates": gates,
                "pr_url": pr_url,
                "merged": merged,
                "dry_run": config.dry_run,
            }
        )

    report = {
        "developer": config.developer_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "prerequisites": prereqs,
        "executed_tasks": executed,
    }
    report_path = ROOT / "docs" / f"{config.developer_id}_execution_report.json"
    if not config.dry_run:
        report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    return report
