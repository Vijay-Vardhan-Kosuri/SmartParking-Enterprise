# Contributing to SmartParking

## Branching Strategy

SmartParking uses a **main-only integration model**:
- `main` is the single protected default branch.
- All changes are developed on feature branches created from `main`:
  - Developer 1: `feature/developer-1-<task-slug>`
  - Developer 2: `feature/developer-2-<task-slug>`
- Never push directly to `main`.
- Every pull request targets `main` and must pass all required GitHub Actions status checks before merging.

## Developer Automation

Both developers have dedicated automation scripts at the repository root:
- `python developer_1.py --dry-run`
- `python developer_2.py --dry-run`

Never hardcode Personal Access Tokens (PATs) in code, configs, or URLs. Authenticate via `gh auth login` or `GITHUB_TOKEN` in your local shell environment.

## Quality Gates

Before opening or merging a PR:
1. Backend: `ruff check .`, `mypy apps config`, `bandit -r apps config -ll`, `pytest`
2. Frontend: `npm run lint`, `npm test`, `npm run build`
3. Security: No `.env` files, secrets, or credentials committed.
