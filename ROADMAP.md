# ScoutLens — Roadmap

<p>
  <img src="https://img.shields.io/badge/Phase%201-Complete-22c55e?style=flat-square" />
  <img src="https://img.shields.io/badge/Phase%202-Complete-22c55e?style=flat-square" />
  <img src="https://img.shields.io/badge/Phase%203-Complete-22c55e?style=flat-square" />
  <img src="https://img.shields.io/badge/Phase%204-Complete-22c55e?style=flat-square" />
  <img src="https://img.shields.io/badge/Phase%205-Planned-94a3b8?style=flat-square" />
  <img src="https://img.shields.io/badge/Phase%206-Planned-94a3b8?style=flat-square" />
  <img src="https://img.shields.io/badge/Phase%207-Planned-94a3b8?style=flat-square" />
</p>

---

## Overview

```
Phase 1 ──── Phase 2 ──── Phase 3 ──── Phase 4 ──── Phase 5 ──── Phase 6 ──── Phase 7
  CRUD       Analytics   Migrations    Perf &       Ingestion    Extended      Auth
  APIs       Metrics     & Testing     Observ.      Pipeline     Analytics
  ✅ Done     ✅ Done      ✅ Done      ✅ Done     ⬜ Planned   ⬜ Planned   ⬜ Planned
```

---

## ✅ Phase 1 — Core CRUD API

> Foundation: data models, REST endpoints, containerised environment.

| # | Item | Status |
|---|------|--------|
| 1 | SQLAlchemy ORM models with indexes (Team, Player, Match, PlayerMatchStat) | ✅ |
| 2 | Pydantic v2 schemas — Base / Create / Update / Response per entity | ✅ |
| 3 | Full CRUD endpoints for all four entities | ✅ |
| 4 | Query filtering — players by `team_id`, matches by `team_id` | ✅ |
| 5 | FastAPI dependency injection for database sessions | ✅ |
| 6 | Dockerised environment (`web` + `postgres` services with healthcheck) | ✅ |
| 7 | Environment variable config via `.env` | ✅ |
| 8 | Demo data seed script (`scripts/seed.py`) | ✅ |
| 9 | Auto-generated Swagger UI at `/docs` | ✅ |

---

## ✅ Phase 2 — Analytics Layer

> Data engineering: aggregate queries, performance metrics.

| # | Item | Status |
|---|------|--------|
| 1 | `goals_per_90` — `SUM(goals) / SUM(minutes) × 90` | ✅ |
| 2 | `assists_per_90` — `SUM(assists) / SUM(minutes) × 90` | ✅ |
| 3 | `avg_rating` — `AVG(rating)` filtered to rated appearances | ✅ |
| 4 | `performance_index` — weighted composite metric | ✅ |
| 5 | `GET /api/v1/players/{id}/metrics` endpoint | ✅ |
| 6 | SQLAlchemy aggregate functions (`func.sum`, `func.avg`) | ✅ |
| 7 | Dedicated `metrics_service.py` — isolated from CRUD services | ✅ |

---

## ✅ Phase 3 — Migrations & Testing

> Reliability: schema versioning and automated test coverage.

| # | Item | Status |
|---|------|--------|
| 1 | Alembic initialised and configured with `DATABASE_URL` | ✅ |
| 2 | `env.py` reads from environment variable, imports `Base` | ✅ |
| 3 | Initial migration generated from current models | ✅ |
| 4 | `pytest` test suite with SQLite in-memory test database | ✅ |
| 5 | Test fixtures — engine, session, TestClient, seeded entities | ✅ |
| 6 | Integration tests for all CRUD endpoints (teams, players, matches, stats) | ✅ |
| 7 | Unit tests for analytics metrics calculations | ✅ |
| 8 | Tests for 404 paths and filter queries | ✅ |

---

## ✅ Frontend Dashboard

> Vanilla SPA served as FastAPI static files — zero build tooling.

| # | Item | Status |
|---|------|--------|
| 1 | Deep-navy design system with teal/blue accents (CSS custom properties) | ✅ |
| 2 | CSS Grid layout — fixed sidebar + scrollable main area | ✅ |
| 3 | Dashboard — summary stat cards + recent matches grid | ✅ |
| 4 | Players page — search/filter + card grid + metrics modal | ✅ |
| 5 | Teams page — card grid with emblem and meta | ✅ |
| 6 | Matches page — search by competition/team + score cards | ✅ |
| 7 | Player metrics modal — animated metric bars + performance index | ✅ |
| 8 | API health status dot in sidebar | ✅ |
| 9 | Hash-based SPA routing, skeleton loading, responsive breakpoints | ✅ |

---

## ✅ Phase 4 — Query Performance & Observability

> Engineering depth: profiling, optimisation, structured logging.

| # | Item | Status |
|---|------|--------|
| 1 | SQLAlchemy query profiling (echo mode + `EXPLAIN ANALYZE` integration) | ✅ |
| 2 | Composite indexes where beneficial (e.g. `player_id + match_id` on stats) | ✅ |
| 3 | Eager loading for relational queries to eliminate N+1 patterns | ✅ |
| 4 | Structured JSON logging with `structlog` | ✅ |
| 5 | Request ID middleware for traceability | ✅ |
| 6 | `/health` endpoint with live database connectivity check | ✅ |
| 7 | Per-request query timing logged at DEBUG level | ✅ |

---

## ⬜ Phase 5 — Data Ingestion Pipeline

> Data platform layer: batch loading, validation, idempotent upserts.

| # | Item |
|---|------|
| 1 | CSV ingestion script for bulk-loading match and player data |
| 2 | Upsert logic (insert-or-update) for safe re-runs |
| 3 | Row-level validation with structured error reporting |
| 4 | StatsBomb JSON schema support (open football data format) |
| 5 | Ingestion summary report (rows inserted / skipped / errored) |

---

## ⬜ Phase 6 — Extended Analytics

> Richer metrics for scouting use cases.

| # | Item |
|---|------|
| 1 | Season-scoped metrics (filter by date range or competition) |
| 2 | `GET /api/v1/teams/{id}/stats` — goals for/against, clean sheets |
| 3 | Player comparison endpoint — side-by-side metrics for two players |
| 4 | Form metrics — rolling last-5-match performance index |
| 5 | Position-normalised percentile rankings across all players |

---

## ⬜ Phase 7 — Authentication & Authorisation

> Readiness for multi-user or public-facing deployment.

| # | Item |
|---|------|
| 1 | JWT-based authentication (`python-jose` or `authlib`) |
| 2 | `POST /auth/token` login endpoint |
| 3 | Protected write endpoints (POST / PATCH / DELETE require auth) |
| 4 | Read endpoints remain public |
| 5 | Basic role model: `admin` (full access) vs `viewer` (read-only) |

---

## Backlog

Ideas under consideration, not yet scheduled into a phase:

- Pagination (`limit` / `offset`) on all list endpoints
- Redis caching layer for expensive metrics queries
- Async SQLAlchemy (`asyncpg`) for fully async database access
- OpenAPI schema export and API versioning strategy
- Alembic downgrade scripts and rollback safety testing
