# Data Accuracy, Transactions, Schema Design & Native Feature Selection

Speed without accuracy produces corrupt financial totals, phantom bookings, and silent data loss. Apply these rules alongside query optimization.

---

## 1. Modern High-Accuracy Schema Standards

| Dimension | Modern Standard | Why It Protects Speed & Accuracy |
| :--- | :--- | :--- |
| **Primary Key** | `BIGINT` identity/auto-increment (single DB) or **UUIDv7** (distributed/public IDs) | Monotonic inserts append to the right edge of the B-Tree, preventing page splits and random I/O while keeping secondary indexes compact |
| **Monetary & Quantities** | `DECIMAL(19,4)` / `NUMERIC(15,2)` or `BIGINT` minor units (cents/rupiah) | Eliminates binary floating-point rounding drift (`0.1 + 0.2 !== 0.3`) |
| **Timestamps** | `TIMESTAMPTZ` (Postgres) / `DATETIME(3)` UTC (MySQL) / ISO-8601 UTC or epoch ms (SQLite) | Avoids DST/timezone shift bugs and MySQL `TIMESTAMP` year-2038 limit |
| **Status / Master Codes** | Normalized master table (`master_presets` / lookup table) OR `VARCHAR` + `CHECK` constraint | Allows runtime updates without locking table DDL (`ALTER TYPE` / `MODIFY ENUM`) |
| **Historical Snapshots** | Store `unit_price_snapshot`, `tax_rate_snapshot`, `route_name_snapshot` on transactional child rows | Updating master prices or names later NEVER rewrites past invoices or settlements |
| **Soft Deletes (`deleted_at`)** | Pair `deleted_at TIMESTAMP NULL` with **Partial Unique Index** (`WHERE deleted_at IS NULL` in PG/SQLite) or generated active flag (MySQL) | Allows re-registering an email/code after soft-delete without breaking `UNIQUE` integrity |
| **Constraints in DB** | `NOT NULL`, `FOREIGN KEY`, `CHECK (amount >= 0)`, `CHECK (end_at > start_at)` | Protects integrity even when multiple services, jobs, or manual imports write to the DB |

---

## 2. Transactions, Isolation & Concurrency Patterns

### A. Choosing the Right Concurrency Guard
1. **Pessimistic Row Locking (`SELECT ... FOR UPDATE`)**:
   - Best for **high-contention balance deductions, ticket seat booking, or stock reservations** inside short transactions (< 100 ms).
   - **Deadlock Prevention**: When locking multiple rows (e.g., transfer from Account A to Account B), ALWAYS lock rows in deterministic ascending primary key order (`WHERE id IN (?, ?) ORDER BY id ASC FOR UPDATE`).
   - **Job Queue Workers (`FOR UPDATE SKIP LOCKED`)**: Allows multiple workers (Postgres & MySQL 8+) to claim pending jobs concurrently without blocking each other or double-processing!
2. **Optimistic Locking (`version` column)**:
   - Best for **form edits / collaborative admin screens** where users hold a screen open for minutes (never hold a DB transaction open during user think-time or HTTP calls!).
   - Pattern: `UPDATE orders SET status = 'shipped', version = version + 1 WHERE id = ? AND version = ?;` -> if `affected_rows === 0`, return HTTP `409 Conflict` and ask user to refresh.
3. **Idempotency Keys**:
   - For payment callbacks, disbursement requests, or retryable API writes, enforce a `UNIQUE (idempotency_key)` constraint + `INSERT ... ON CONFLICT DO NOTHING` / `ON DUPLICATE KEY` so retries never create duplicate ledger rows.

### B. Transaction Hygiene Checklist
- Never run external HTTP/AI/webhook calls, file uploads, or email sends inside an open database transaction.
- Set `statement_timeout` (Postgres) or `max_execution_time` (MySQL) so runaway reporting queries cannot exhaust connection pools.
- Retry serialization failures (`SQLSTATE 40001` in Postgres, `Error 1213` deadlock in MySQL, `SQLITE_BUSY` in SQLite) with bounded exponential backoff + jitter.

---

## 3. Decision Guide: App Query vs View vs Materialized View vs Stored Procedure vs Trigger

| Mechanism | Use When | Avoid When |
| :--- | :--- | :--- |
| **Repository App Query (ORM / Query Builder)** | Simple 1-3 table CRUD, dynamic user search filters, paginated lists with eager/keyset loading | Duplicating complex >4-table financial formulas across 5 controllers |
| **Database View (`v_...`)** | Standardizing a reusable read-only projection (>3-4 joins) shared across web menus, reports, and BI tools | Stacking Views on top of Views (nested views hide double-joins and confuse optimizers!) |
| **Materialized View / Summary Table** | Heavy dashboards, KPI rollups, monthly settlements where slight staleness (seconds/minutes) is acceptable | Real-time balance/quota checks that must reflect the exact current millisecond |
| **Stored Procedure / RPC (`sp_...`)** | Atomic multi-table ledger mutations (`withdrawal`, `void`, `settlement`), eliminating multi-hop network latency, or enforcing strict `SECURITY DEFINER` boundaries | General CRUD business logic that changes weekly and needs rich unit-testing/versioning in app code |
| **Database Trigger** | Audit trail logging, maintaining SQLite/MySQL summary tables, enforcing cross-row invariants that cannot be expressed in `CHECK` | Hidden side effects that make debugging impossible or trigger cascading HTTP/external work |

---

## 4. Zero-Downtime Schema Migrations (Expand-and-Contract)

Never execute destructive breaking DDL (`RENAME COLUMN`, `DROP COLUMN`, `ALTER COLUMN TYPE` full rewrite, non-concurrent index lock) in a single deploy on live production tables:
1. **Expand**: Add the new nullable column / new table / `CREATE INDEX CONCURRENTLY` (PG) or `ALGORITHM=INSTANT/INPLACE` (MySQL).
2. **Dual-Write & Batched Backfill**: Deploy code writing to both old and new columns; backfill historical rows in throttled batches (500-5,000 rows per transaction with short pauses).
3. **Switch Reads & Enforce Constraints**: Validate parity, add `NOT VALID` check constraint + `VALIDATE CONSTRAINT` (PG avoids full table lock!), switch reads to the new column.
4. **Contract**: Remove old writes, drop old column/index in a later cleanup migration after rollback window passes.
