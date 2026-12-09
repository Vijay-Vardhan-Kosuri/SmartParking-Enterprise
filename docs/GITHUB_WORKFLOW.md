# SmartParking GitHub Workflow

## Main-Only Branching Model
- `main` is the single protected integration branch (no `develop`, `developer1`, or `developer2` long-lived branches).
- Developers create short-lived feature branches directly from `main`:
  - `feature/developer-1-<slug>`
  - `feature/developer-2-<slug>`
- Pull requests target `main` and require green status checks from:
  - `SmartParking Full CI / Env & Contract Check`
  - `SmartParking Full CI / Backend Tests & Migrations (MySQL)`
  - `SmartParking Full CI / Frontend Tests & Production Build`
  - `Security & Code Quality / Code Quality & Security`
