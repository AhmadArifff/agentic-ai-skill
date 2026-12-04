---
name: database-architect
description: >-
  Modern multi-database architecture, high-accuracy schema design, and fast
  relational GET query optimization across PostgreSQL 17/18 (Supabase), MySQL
  8.4 LTS / MariaDB, SQLite WAL, and other SQL/NoSQL engines, plus ORM loading
  patterns (Laravel Eloquent, Prisma, Drizzle, SQLAlchemy). Enforces a
  Measure-First (`EXPLAIN ANALYZE`) and Mandatory Internet Research-First
  protocol to verify current engine/framework documentation before proposing
  version-specific features. Covers N+1 elimination, Anti-Cartesian JOINs,
  LATERAL JOIN, Keyset pagination, Covering/Partial/Functional indexes, UUIDv7,
  Views, Materialized Views, Stored Procedures, Triggers, Window Functions,
  RLS optimization, ACID accuracy, locking, and includes a zero-dependency
  static SQL/schema auditor (`scripts/sql_audit.py`). Use whenever designing
  schemas, optimizing slow relational queries or multi-table GET endpoints,
  creating Views/Materialized Views/Stored Procedures/Indexes, auditing SQL
  migrations, or choosing native database features.
---

# Database Architect (`database-architect`)

> **Distilled From & Attributed To**: Official engineering practices from [`supabase/agent-skills`](https://github.com/supabase/agent-skills) (`supabase-postgres-best-practices`, MIT), [`planetscale/database-skills`](https://github.com/planetscale/database-skills) (`mysql` & `postgres`, MIT, vendor-neutralized), PostgreSQL 17/18, MySQL 8.4 LTS, SQLite WAL official docs, and verified Agentic AI Hub production cases.
> **Core Mission**: Deliver **fast relational data loading (`GET`)**, **high data accuracy (ACID & constraints)**, and **modern engine-native database architecture** without guessing stale syntax.

---

## 1. Progressive Disclosure: Read Only What Your Task Needs

| Task / Question | Reference / Tool to Load | Focus |
| :--- | :--- | :--- |
| Slow `GET` endpoints, N+1 queries, multi-table joins, Top-N per parent, deep pagination, ORM eager loading | [`references/relational-loading-and-orm.md`](./references/relational-loading-and-orm.md) | `JOIN` vs `WHERE IN` vs `LATERAL JOIN`, Keyset pagination, Laravel Eloquent, Prisma `relationJoins`, Drizzle, SQLAlchemy, View anti-double-join |
| Engine-specific native tuning & features (Postgres/Supabase, MySQL/MariaDB, SQLite WAL, or other engines) | [`references/engine-playbooks.md`](./references/engine-playbooks.md) | Views, Materialized Views, Stored Procedures, Triggers, Indexes, RLS `(select auth.uid())`, MVCC/VACUUM, InnoDB locking, WAL PRAGMAs |
| Schema design, financial/transactional accuracy, locking, zero-downtime migrations, SP vs View vs App code | [`references/accuracy-transactions-and-schema.md`](./references/accuracy-transactions-and-schema.md) | `DECIMAL`/minor-units, Snapshot columns, UUIDv7 vs BIGINT, `FOR UPDATE SKIP LOCKED`, Optimistic Locking, Expand-Contract migrations |
| Checking unfamiliar DBs, latest engine releases (PG 18+, MySQL 9+, MSSQL, MongoDB, ClickHouse, Turso) or ORM APIs | [`references/internet-research-protocol.md`](./references/internet-research-protocol.md) | Mandatory `search_web` verification checklist, official doc domains, and citation rule |
| Automated local static audit of `.sql` dumps, migrations, Views, SPs, or raw queries | [`scripts/sql_audit.py`](./scripts/sql_audit.py) | Zero-dependency Python stdlib scanner (`python -B skills/database-architect/scripts/sql_audit.py <path>`) |

---

## 2. Mandatory 6-Step Database Engineering Workflow

Execute these steps in order on every database design or optimization task:

1. **Detect Engine, Version & Framework First**:
   - Inspect project files (`composer.json`, `package.json`, `prisma/schema.prisma`, `drizzle.config.*`, `.env.example`, SQL dumps, `docker-compose.yml`) to identify the exact **database engine + version** and **ORM/framework + version**.
   - Never apply PostgreSQL-only syntax (e.g., `INCLUDE`, `CONCURRENTLY`, `LATERAL`, `MATERIALIZED VIEW`, `RETURNING` differences) to MySQL or SQLite without verifying compatibility.
2. **Internet Research-First Check (Mandatory Freshness Gate)**:
   - Before recommending version-sensitive syntax, new engine features (e.g., PostgreSQL 18 AIO / B-Tree Skip Scan / `uuidv7()`, MySQL 8.4/9.x, MariaDB 11.x, Prisma/Drizzle/Laravel updates), or any engine outside the core three (MSSQL, Oracle, MongoDB, ClickHouse, Turso/LibSQL), run `search_web` against official documentation per [`references/internet-research-protocol.md`](./references/internet-research-protocol.md).
   - State the verified engine/framework version explicitly in your design note so recommendations never rely on stale memory.
3. **Measure Before Tuning (`EXPLAIN ANALYZE`)**:
   - Never guess index or query changes blindly. Inspect execution plans (`EXPLAIN (ANALYZE, BUFFERS)` in Postgres; `EXPLAIN ANALYZE` / `performance_schema` in MySQL; `EXPLAIN QUERY PLAN` in SQLite) and run `python -B skills/database-architect/scripts/sql_audit.py` on SQL/migration files.
4. **Choose the Optimal Native Mechanism (Engine-Adaptive)**:
   - Use the **Feature & Relational Loading Matrix** (Sections 3 & 4 below) to pick the simplest mechanism that delivers sub-second speed AND strict data accuracy (Index -> Eager/Batch Load -> `LATERAL JOIN` / Window Function -> View -> Materialized View / Summary Table -> Stored Procedure).
5. **Respect Project Sovereignty & Zero-Direct-CRUD**:
   - On projects enforcing **Zero-Direct-CRUD** (such as MySQL/phpMyAdmin workflows governed by `rules/20-database.md`), NEVER execute `INSERT`/`UPDATE`/`DELETE`/`ALTER`/`CREATE VIEW`/`CREATE PROCEDURE` directly against the live DB; deliver complete reviewed SQL DDL + rollback scripts for human execution.
   - Always check existing View definitions in the latest SQL dump before joining a View in ORM/Query Builder (**Anti-Double-Join Rule**).
6. **Verify Both Speed AND Data Accuracy**:
   - Prove row-count parity, exact financial totals (`DECIMAL`/integer cents), `NULL`/unassigned handling, preserved `ORDER BY` contracts, and execution plan shift (Seq/Full Scan -> Index/Index-Only Scan).

---

## 3. Fast Relational `GET` Decision Matrix (Speed + Accuracy)

| Relational `GET` Pattern | Best Strategy | Anti-Pattern to Reject |
| :--- | :--- | :--- |
| **1-to-1 / Many-to-1** (e.g., Orders + Customer) | Single-query `LEFT JOIN` (or ORM `with()` / `relationJoins`) with explicit column projection | `SELECT *` or N+1 loop queries per parent row |
| **1-to-Many (Multiple Sibling Child Tables)** (e.g., Order + Items + Payments + Logs) | **Batched 2-step `WHERE parent_id IN (...)` / `= ANY($1)`** (Eloquent `with()`, Prisma batch, Drizzle relational) | Joining 2+ independent 1-to-Many tables in one flat `JOIN` (causes **Cartesian row explosion** and inflates `SUM`/`COUNT`!) |
| **Top-N Latest Child per Parent** (e.g., latest 1-3 logs/prices per vehicle) | **`LATERAL JOIN`** (PG/MySQL 8+) or **`ROW_NUMBER() OVER (PARTITION BY ...)`** CTE with composite index `(parent_id, created_at DESC)` | Fetching all child rows into app memory and slicing in PHP/JS |
| **Multi-Table Aggregation / Dashboard List** (>3-4 joins, reused across menus) | **Database View (`v_...`)** audited for zero double-joins; upgrade to **Materialized View** (PG) or **Trigger/Scheduled Summary Table** (MySQL/SQLite) for heavy analytics | Re-running correlated subqueries or `DATE(col)` filters per row |
| **Deep Pagination / Infinite Feed** | **Keyset / Cursor Pagination** (`WHERE (created_at, id) < (?, ?) ORDER BY created_at DESC, id DESC LIMIT N`) | `OFFSET 50000` ($O(N)$ scan and buffer thrashing) |
| **Read-Heavy Lookup + High Concurrency** | **Covering Index** (`INCLUDE` in PG / composite in MySQL/SQLite) + **Partial Index** (`WHERE deleted_at IS NULL`) | Indexing low-cardinality flags alone or adding redundant overlapping indexes |

---

## 4. Engine-Native Capability Matrix (Use What Your Database Actually Supports)

| Native Capability | PostgreSQL 17/18 & Supabase | MySQL 8.4 LTS / MariaDB | SQLite (WAL Mode) |
| :--- | :--- | :--- | :--- |
| **Views (`v_...`)** | Yes (plus `security_invoker = true` in PG 15+) | Yes (`SQL SECURITY INVOKER`; beware double-join!) | Yes (read-only virtual views) |
| **Materialized Views** | **Native** (`REFRESH MATERIALIZED VIEW CONCURRENTLY` with unique index) | No native MV -> use **Summary Table + Scheduled Event / Trigger / SP** | No native MV -> use **Summary Table + Triggers** |
| **Stored Procedures / Functions** | **PL/pgSQL / SQL Functions** (`rpc` in Supabase; `SET search_path = public, pg_temp` if `SECURITY DEFINER`) | **SQL/PSM Procedures** (`SQL SECURITY INVOKER`, `EXIT HANDLER FOR SQLEXCEPTION`, `FOR UPDATE`) | **Not supported natively** -> keep atomic multi-statement logic inside explicit `BEGIN IMMEDIATE ... COMMIT` in app Service |
| **Window Functions & CTEs** | Full (`LATERAL`, Recursive CTE, `MATERIALIZED`/`NOT MATERIALIZED` CTE hints) | Full in MySQL 8.0+ (`LATERAL`, Window Functions, Recursive CTE) | Window Functions & CTEs supported (no `LATERAL`) |
| **Advanced Indexes** | B-Tree (Skip Scan in PG 18), Covering (`INCLUDE`), Partial (`WHERE`), GIN (JSONB/FTS), GiST, BRIN, `pgvector` | InnoDB Clustered PK, Composite/Covering, Functional `((UPPER(col)))`, Generated Columns, Fulltext, **Invisible Indexes** | B-Tree, Partial (`WHERE`), Expression Indexes, `WITHOUT ROWID`, `FTS5` |
| **Modern Primary Key** | `BIGINT GENERATED ALWAYS AS IDENTITY` or native `uuidv7()` (PG 18) / `pg_uuidv7` | `BIGINT UNSIGNED AUTO_INCREMENT` or ordered binary UUID (`UUID_TO_BIN(uuid, 1)`) | `INTEGER PRIMARY KEY` (rowid alias) or `TEXT` UUIDv7 (`STRICT` table) |
| **Concurrency & Locking** | MVCC (`READ COMMITTED` default), `FOR UPDATE SKIP LOCKED`, Advisory Locks, PgBouncer | InnoDB `REPEATABLE READ` (gap locks; use `READ COMMITTED` for hot contention), `FOR UPDATE SKIP LOCKED` | `PRAGMA journal_mode = WAL; synchronous = NORMAL; busy_timeout = 5000;` (`BEGIN IMMEDIATE` for writes) |
| **Online Index / DDL** | `CREATE INDEX CONCURRENTLY` (outside transaction) | `ALGORITHM=INSTANT` / `INPLACE, LOCK=NONE` | Expand-contract table rebuild inside short transaction |

---

## 5. High Data Accuracy Non-Negotiables

1. **Zero Floating-Point Drift**: Always use `DECIMAL(19,4)` / `NUMERIC(15,2)` or integer minor units (`cents`/`rupiah`) for money, quantities, and tax rates. Never `FLOAT`/`DOUBLE`.
2. **Immutable Historical Snapshots**: For transactional tables (invoices, tickets, orders, payouts), store snapshot values (unit price, tariff, tax, discount rule) at write time so editing master tables never corrupts historical reports.
3. **Database-Enforced Integrity**: Enforce `FOREIGN KEY`, `NOT NULL`, `CHECK` constraints, and partial `UNIQUE` constraints inside the database schema, not only in frontend/ORM validators.
4. **Atomic Writes & Race-Condition Immunity**: Wrap multi-table financial/quota mutations in ACID transactions with consistent lock ordering (`ORDER BY id`) and `SELECT ... FOR UPDATE` (or `SKIP LOCKED` for queues) or Optimistic Locking (`WHERE id = ? AND version = ?`).
5. **Zero Silent Data Censorship**: Handle `NULL` / unassigned foreign keys explicitly (`LEFT JOIN`, `IS NULL` filter branches); never add blind `WHERE fk_id > 0` filters that silently hide valid unallocated rows.

---

## 6. Local Static SQL & Schema Auditor (`scripts/sql_audit.py`)

Run before delivering migrations, Views, Stored Procedures, or SQL optimizations (zero external dependencies):

```powershell
# Audit a single SQL dump, migration, or query file
python -B skills/database-architect/scripts/sql_audit.py path/to/query_or_migration.sql --dialect auto

# Audit an entire migrations/ or database/ directory as JSON
python -B skills/database-architect/scripts/sql_audit.py database/migrations --dialect mysql --json
python -B skills/database-architect/scripts/sql_audit.py prisma/migrations --dialect postgres --json
```

---

## 7. Zero-Overlap Routing Within the Agentic AI Hub

| Need | Primary Hub Skill / Rule | Boundary |
| :--- | :--- | :--- |
| Schema design, relational `GET` tuning, Views/MVs/SPs/Triggers, indexing, `EXPLAIN`, multi-DB optimization, & SQL audit | **`database-architect`** | Dedicated database specialist; pairs with `backend` and `backend-engineer` role |
| Supabase Storage Buckets (documents/images/TUS/Signed URLs/Image Transformations), Supabase Auth/`@supabase/ssr`, Edge Functions, Realtime, CLI/MCP, & Supabase-specific RLS/API traps | [`supabase`](../supabase/SKILL.md) | Dedicated Supabase platform & storage specialist; pair with `database-architect` for heavy Postgres query tuning on Supabase |
| REST API contracts, Express/Laravel controllers, Better Auth/JWT, Redis locks, Docker/CI | [`backend`](../backend/SKILL.md) | Application & API layer outside deep DB internals |
| Shuttle project-specific governance (`transport_system` vs `sunjaya_dev`, Zero-Direct-CRUD phpMyAdmin) | [`rules/20-database.md`](../../rules/20-database.md) & [`rules/21-database-reasoning.md`](../../rules/21-database-reasoning.md) | Local project rules take 100% precedence when active |
| Security audit across auth/RBAC/IDOR/PII redaction | [`defensive-security-review`](../defensive-security-review/SKILL.md) | Broad app security beyond DB RLS/SP hygiene |
| High-volume streaming Excel `.xlsx` export from DB queries | [`excel-export`](../excel-export/SKILL.md) | Streaming spreadsheet serialization after DB query is optimized |
