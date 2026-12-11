#!/usr/bin/env python3
"""
Developer 1 GitHub Automation Script for SmartParking.
Supports: `python developer_1.py run-all --push --merge --allow-empty --no-wait`
and `DEV1_GIT_NAME`, `DEV1_GIT_EMAIL`, `DEVELOPER_1_GITHUB_TOKEN`.
"""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

from scripts.dev_automation_core import AutomationConfig, execute_developer_workflow

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="SmartParking Developer 1 Automation")
    parser.add_argument(
        "command",
        nargs="?",
        default="run",
        choices=["run", "run-all"],
        help="Use `run-all` to process all pending tasks",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate without committing or pushing")
    parser.add_argument("--max-tasks", type=int, default=1, help="Number of pending tasks to process")
    parser.add_argument("--push", action="store_true", help="Push branch and open PR (default)")
    parser.add_argument("--merge", action="store_true", help="Merge PR into main (default)")
    parser.add_argument("--no-merge", action="store_true", help="Create PRs without merging")
    parser.add_argument("--no-wait", action="store_true", help="Merge immediately without polling checks")
    parser.add_argument("--allow-empty", action="store_true", help="Allow empty commits if needed")
    parser.add_argument("--git-name", default=None, help="Git author/committer name override")
    parser.add_argument("--git-email", default=None, help="Git author/committer email override")
    args = parser.parse_args()

    max_tasks = 999 if args.command == "run-all" else args.max_tasks
    auto_merge = False if args.no_merge else True

    config = AutomationConfig(
        developer_id="developer_1",
        manifest_path=ROOT / "docs" / "developer_1_tasks.json",
        branch_prefix="feature/developer-1-",
        base_branch="main",
        dry_run=args.dry_run,
        max_tasks=max_tasks,
        auto_merge=auto_merge,
        no_wait=args.no_wait,
        allow_empty=args.allow_empty,
        git_name=args.git_name or os.environ.get("DEV1_GIT_NAME"),
        git_email=args.git_email or os.environ.get("DEV1_GIT_EMAIL"),
        token_env_keys=("DEVELOPER_1_GITHUB_TOKEN", "GH_TOKEN", "GITHUB_TOKEN"),
    )
    report = execute_developer_workflow(config)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
