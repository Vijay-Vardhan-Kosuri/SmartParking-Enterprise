#!/usr/bin/env python3
"""
SmartParking Meaningful Lines of Code (LOC) Reporter.
Counts source and test lines separately while excluding dependencies,
build outputs, generated migrations, virtual environments, and caches.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

EXCLUDED_DIRS = {
    ".git",
    "node_modules",
    ".venv",
    "venv",
    "dist",
    "build",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    "coverage",
    "htmlcov",
    "playwright-report",
    "test-results",
    "migrations",
    "staticfiles",
}

SOURCE_EXTS = {".py", ".ts", ".tsx", ".js", ".jsx", ".css", ".html", ".yml", ".yaml", ".md", ".sql", ".sh"}


def is_excluded(path: Path) -> bool:
    return any(part in EXCLUDED_DIRS for part in path.parts)


def count_lines(file_path: Path) -> int:
    try:
        text = file_path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return 0
    return sum(1 for line in text.splitlines() if line.strip())


def generate_report() -> dict:
    backend_src = 0
    backend_tests = 0
    frontend_src = 0
    frontend_tests = 0
    docs_and_devops = 0
    backend_test_files = 0
    frontend_test_files = 0

    for path in ROOT.rglob("*"):
        if not path.is_file() or is_excluded(path) or path.suffix not in SOURCE_EXTS:
            continue
        if path.name in ("package-lock.json",):
            continue

        rel = path.relative_to(ROOT)
        lines = count_lines(path)
        parts = rel.parts

        if parts[0] == "backend":
            if "tests" in parts or path.name.startswith("test_"):
                backend_tests += lines
                if path.suffix == ".py" and path.name.startswith("test_"):
                    backend_test_files += 1
            else:
                backend_src += lines
        elif parts[0] == "frontend":
            if "tests" in parts or ".test." in path.name or ".spec." in path.name:
                frontend_tests += lines
                if ".test." in path.name or ".spec." in path.name:
                    frontend_test_files += 1
            else:
                frontend_src += lines
        else:
            docs_and_devops += lines

    total_loc = backend_src + backend_tests + frontend_src + frontend_tests + docs_and_devops
    return {
        "backend_source_loc": backend_src,
        "backend_test_loc": backend_tests,
        "frontend_source_loc": frontend_src,
        "frontend_test_loc": frontend_tests,
        "docs_and_devops_loc": docs_and_devops,
        "total_meaningful_loc": total_loc,
        "backend_test_files": backend_test_files,
        "frontend_test_files": frontend_test_files,
        "total_test_files": backend_test_files + frontend_test_files,
    }


if __name__ == "__main__":
    report = generate_report()
    print(json.dumps(report, indent=2))
