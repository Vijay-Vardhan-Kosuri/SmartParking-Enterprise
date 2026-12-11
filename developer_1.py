#!/usr/bin/env python3
"""
Developer 1 GitHub Automation Script for SmartParking.
Owns: Authentication, User Management, RBAC, Facilities, Zones, Slots,
Frontend Auth, Super Admin Dashboard, Administrator Dashboard, and related tests/docs.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from scripts.dev_automation_core import AutomationConfig, execute_developer_workflow

ROOT = Path(__file__).resolve().parent


def main() -> None:
    parser = argparse.ArgumentParser(description="SmartParking Developer 1 Automation")
    parser.add_argument("--dry-run", action="store_true", help="Validate without committing or pushing")
    parser.add_argument("--max-tasks", type=int, default=1, help="Number of pending tasks to process")
    parser.add_argument("--no-merge", action="store_true", help="Create PRs without waiting/merging")
    parser.add_argument("--git-name", default=None, help="Git author/committer name override")
    parser.add_argument("--git-email", default=None, help="Git author/committer email override")
    args = parser.parse_args()

    config = AutomationConfig(
        developer_id="developer_1",
        manifest_path=ROOT / "docs" / "developer_1_tasks.json",
        branch_prefix="feature/developer-1-",
        base_branch="main",
        dry_run=args.dry_run,
        max_tasks=args.max_tasks,
        auto_merge=not args.no_merge,
        git_name=args.git_name,
        git_email=args.git_email,
    )
    report = execute_developer_workflow(config)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
