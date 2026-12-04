# Mandatory Internet Research-First Protocol (Database Freshness Gate)

Database engines and ORMs ship major planner and syntax improvements every year (e.g., PostgreSQL 17/18 AIO, B-Tree Skip Scan, native `uuidv7()`; MySQL 8.4 LTS / 9.x; Prisma `relationJoins`; Drizzle relational APIs; Laravel 11/12 Eloquent improvements). **Never rely on stale memory when version-specific behavior or an unfamiliar engine is involved.**

---

## 1. When Live Internet Verification (`search_web`) Is Mandatory

Run at least one targeted `search_web` query BEFORE proposing DDL, indexes, PRAGMAs, or ORM code whenever ANY of the following holds:
1. **Engine Version Check**: The project uses a recent or specific major version (e.g., PostgreSQL 17/18, MySQL 8.4/9.x, MariaDB 11.x, SQLite 3.45+, Supabase latest) and you plan to use version-gated features (`uuidv7()`, `security_invoker`, `ALGORITHM=INSTANT`, `STRICT`, `LATERAL`, `SKIP LOCKED`, `pg_stat_io`).
2. **ORM / Framework Feature Verification**: You recommend an ORM feature whose API changed across releases (Prisma `relationJoins` / TypedSQL, Drizzle relational queries v2, Laravel Eloquent `withRelationshipAutoloading` / `chaperone` / `latestOfMany`, SQLAlchemy 2.x).
3. **Non-Core Database Engine**: The project uses SQL Server (MSSQL), Oracle, MongoDB, ClickHouse, DuckDB, CockroachDB, PlanetScale Vitess, Neon, or Turso/LibSQL.
4. **Uncertain Syntax or Locking Behavior**: Any DDL command where online vs table-locking behavior differs by minor version (e.g., MySQL `ALTER TABLE` `ALGORITHM=INSTANT` limits, PostgreSQL `ALTER TYPE` lock levels).

---

## 2. Official Authoritative Sources (Prioritize These Domains)

| Ecosystem | Official Documentation Domain(s) |
| :--- | :--- |
| **PostgreSQL** | `postgresql.org/docs/current/` |
| **Supabase** | `supabase.com/docs/guides/database/` |
| **MySQL** | `dev.mysql.com/doc/refman/8.4/en/` |
| **MariaDB** | `mariadb.com/kb/en/` |
| **SQLite** | `sqlite.org/docs.html` |
| **Laravel Eloquent** | `laravel.com/docs/` |
| **Prisma** | `prisma.io/docs/` |
| **Drizzle ORM** | `orm.drizzle.team/docs/` |
| **SQLAlchemy** | `docs.sqlalchemy.org/` |
| **SQL Server / MongoDB / ClickHouse** | `learn.microsoft.com`, `mongodb.com/docs/`, `clickhouse.com/docs/` |

---

## 3. Ready-to-Use Search Query Templates

Replace `<engine>`, `<version>`, and `<topic>` with the project's actual stack:
- **Engine feature check**: `<engine> <version> official docs <feature> performance locking limitations`
- **Index & query plan check**: `<engine> <version> EXPLAIN ANALYZE covering index partial index best practices`
- **ORM relational loading**: `<orm> <version> prevent N+1 eager loading relation joins cursor pagination official docs`
- **Procedure / View / MV check**: `<engine> <version> materialized view OR stored procedure security invoker concurrent refresh`

---

## 4. Citation & Honesty Output Requirement

Whenever you verify a feature or limitation via `search_web`:
1. State the exact **Engine + Version** (and **ORM + Version**) the recommendation targets.
2. Note briefly if a feature requires a newer version than the user's current database, and provide the exact compatible fallback for their installed version.
3. If internet search is unavailable in an offline environment, state plainly that syntax was not live-verified against current docs and mark version-sensitive clauses for testing on staging first.
