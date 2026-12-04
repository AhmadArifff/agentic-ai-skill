# Engine-Specific Optimization Playbooks (PostgreSQL, MySQL, SQLite & Beyond)

Distilled from official engine documentation, `supabase/agent-skills` (MIT), and `planetscale/database-skills` (MIT, vendor-neutralized).

---

## 1. PostgreSQL 17/18 & Supabase

### A. Diagnostics First
- Always run `EXPLAIN (ANALYZE, BUFFERS)` (PG 18 includes `BUFFERS` by default with `EXPLAIN ANALYZE`).
- Enable `pg_stat_statements` to find top queries by `total_exec_time` and `mean_exec_time`.
- Watch for: `Seq Scan` on large tables, huge discrepancy between `estimated rows` vs `actual rows` (stale stats -> `ANALYZE`), `External Merge Disk` sort (raise `work_mem` selectively), high `Buffers: shared read` (missing covering/partial index).

### B. Indexing Power Tools
1. **Always Index Foreign Keys**: PostgreSQL does **NOT** automatically create indexes on `FOREIGN KEY` columns. Missing FK indexes slow both parent `DELETE` cascades and child `JOIN` lookups.
2. **Covering Index (`INCLUDE`) for Index-Only Scans**:
   ```sql
   CREATE INDEX CONCURRENTLY idx_orders_customer_covering
   ON orders (customer_id, created_at DESC)
   INCLUDE (status, total_amount);
   ```
3. **Partial Index (Dramatically Smaller Index Size)**:
   ```sql
   CREATE INDEX CONCURRENTLY idx_orders_open
   ON orders (customer_id, created_at DESC)
   WHERE status IN ('pending', 'processing') AND deleted_at IS NULL;
   ```
4. **Right Index Type**:
   - `B-Tree`: equality, range, `ORDER BY` (PG 18 adds **B-Tree Skip Scan** on low-cardinality leading columns).
   - `GIN`: `JSONB` (`jsonb_path_ops` for `@>` containment), arrays, `tsvector` full-text search, `pg_trgm` substring/fuzzy search.
   - `BRIN`: huge append-only time-series/log tables (>10M rows, 100x smaller than B-Tree).
   - `HNSW` (`pgvector`): semantic/embedding similarity search.
5. **Audit Unused & Duplicate Indexes**: Query `pg_stat_user_indexes` (`idx_scan = 0`) before adding more indexes; every extra index slows `INSERT`/`UPDATE` and breaks HOT (Heap-Only Tuple) updates.

### C. Views, Materialized Views, Functions & RLS
- **Views**: In PG 15+, set `WITH (security_invoker = true)` on views so underlying table RLS policies apply to the calling user rather than the view owner.
- **Materialized Views (Fast Analytics)**:
  ```sql
  CREATE MATERIALIZED VIEW mv_daily_revenue AS
  SELECT date_trunc('day', created_at) AS day, route_id,
         COUNT(*) AS tx_count, SUM(total_amount) AS revenue
  FROM ticket_transactions
  WHERE status = 'paid'
  GROUP BY 1, 2;

  -- Unique index REQUIRED for non-blocking concurrent refresh:
  CREATE UNIQUE INDEX idx_mv_daily_revenue_pk ON mv_daily_revenue (day, route_id);

  -- Refresh without blocking readers:
  REFRESH MATERIALIZED VIEW CONCURRENTLY mv_daily_revenue;
  ```
- **RLS Performance Rule (100x+ Speedup)**:
  - BAD: `USING (auth.uid() = user_id)` (evaluates `auth.uid()` per row).
  - GOOD: `USING ((SELECT auth.uid()) = user_id)` (PostgreSQL initPlan evaluates once per query!) AND ensure `user_id` is indexed.
- **`SECURITY DEFINER` Hardening**: Always place helper functions in a non-exposed `private` schema, set `SET search_path = public, pg_temp` (or `''` with fully qualified table names), check `(SELECT auth.uid())` explicitly inside the body, and `REVOKE EXECUTE ... FROM PUBLIC`.
- **Connection Pooling**: Use PgBouncer / Supabase Transaction Pooler (`port 6543`) for serverless/high-concurrency apps; disable session-level prepared statements when in transaction pooling mode.
- **PostgreSQL 18 Native Features**: Native `uuidv7()`, Asynchronous I/O (`io_method`), B-Tree Skip Scan, self-join elimination, and automatic `OR`-to-`ANY(ARRAY[...])` planner rewrites.

---

## 2. MySQL 8.4 LTS & MariaDB

### A. InnoDB Physical Reality (Clustered Index)
- Every InnoDB table is physically sorted by its **Primary Key**, and **every secondary index silently appends the PK bytes** to its leaf nodes!
- **Golden PK Rule**:
  - Prefer narrow monotonic `BIGINT UNSIGNED AUTO_INCREMENT` (8 bytes).
  - Never use random `VARCHAR(36)` UUIDv4 as clustered PK on high-write tables (destroys buffer pool locality and bloats every secondary index). If external UUIDs are needed, either keep `BIGINT` as internal PK + indexed `uuid` secondary column, OR store time-ordered UUIDv7 in `BINARY(16)` (`UUID_TO_BIN(uuid, 1)`).
- Always use `ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci` (never legacy `utf8`/`utf8mb3` or `MyISAM`).

### B. Indexing, Functional Indexes & Online Maintenance
- **Leftmost Prefix Rule**: Composite index `(a, b, c)` should put **equality columns first, range/sort columns last**. A range predicate (`>`, `BETWEEN`) stops index lookup for subsequent columns.
- **Generated Columns + Functional Indexes (MySQL 8.0+)**:
  ```sql
  -- Functional index on expression (sargable without extra storage):
  CREATE INDEX idx_users_lower_email ON users ((LOWER(email)));

  -- Generated column for JSON field indexing:
  ALTER TABLE events
    ADD COLUMN event_type VARCHAR(64) GENERATED ALWAYS AS (JSON_UNQUOTE(JSON_EXTRACT(payload, '$.type'))) VIRTUAL,
    ADD INDEX idx_events_type (event_type);
  ```
- **Invisible Indexes (Safe Index Deletion)**: Test removing a suspected unused index before dropping it:
  `ALTER TABLE orders ALTER INDEX idx_old_unused INVISIBLE;` -> monitor `performance_schema` -> `DROP INDEX` only after confirming zero regressions.
- **Audit Red Flags in `EXPLAIN` / `EXPLAIN ANALYZE`**: Watch for `type: ALL`, `Using filesort`, `Using temporary`. Inspect `performance_schema.events_statements_summary_by_digest ORDER BY count_star DESC` to catch N+1 bursts in production.
- **Online DDL**: Prefer `ALTER TABLE ... ALGORITHM=INSTANT` or `ALGORITHM=INPLACE, LOCK=NONE` when supported to prevent locking live tables.

### C. Stored Procedures, Views & Locking
- **Views**: MySQL has no native Materialized View. For heavy >4-table dashboards, create clean `v_...` views (strictly avoiding double-joins in Repository code!) OR maintain a dedicated `summary_...` table updated via Stored Procedure / scheduled event.
- **Stored Procedures**: Always set `SQL SECURITY INVOKER`, wrap atomic writes in `START TRANSACTION ... COMMIT` with `DECLARE EXIT HANDLER FOR SQLEXCEPTION BEGIN ROLLBACK; ... END;`, and lock target rows in consistent PK order using `SELECT ... FOR UPDATE`.
- **Gap Locks**: InnoDB default isolation `REPEATABLE READ` takes gap/next-key locks on range scans, which can trigger deadlocks (`Error 1213`) under high concurrent inserts. Consider `READ COMMITTED` for high-contention OLTP workloads and always retry Error 1213 with short jittered backoff.

---

## 3. SQLite (WAL Mode: Local Studio, Edge & Embedded Apps)

### A. Mandatory Connection Pragmas (Apply on Every Connection Open!)
```sql
PRAGMA journal_mode = WAL;          -- Concurrent readers alongside 1 writer
PRAGMA synchronous = NORMAL;        -- Safe & dramatically faster in WAL mode
PRAGMA foreign_keys = ON;           -- OFF by default in SQLite! Must enable per connection
PRAGMA busy_timeout = 5000;         -- Wait 5s instead of immediate SQLITE_BUSY error
PRAGMA cache_size = -64000;         -- ~64 MB page cache in RAM (negative = KiB)
PRAGMA temp_store = MEMORY;         -- Keep temp sort/CTE tables in RAM
```

### B. Schema & Query Optimization
- Use **`STRICT`** tables (SQLite 3.37+) to reject type-affinity bugs (e.g., accidentally storing `"abc"` in an `INTEGER` column).
- Use **`WITHOUT ROWID`** for compact composite-PK lookup/junction tables.
- SQLite **does NOT auto-index Foreign Keys**: explicitly create indexes on every FK column used in `JOIN` or `ON DELETE CASCADE`.
- Supports **Partial Indexes** (`WHERE deleted_at IS NULL`), **Expression Indexes**, **Window Functions**, **CTEs**, and **`FTS5`** full-text search.
- **No Native Stored Procedures or Materialized Views**:
  - Wrap batch writes in explicit transactions (`BEGIN IMMEDIATE ... COMMIT` to avoid write-upgrade `SQLITE_BUSY` deadlocks!).
  - For pre-computed heavy aggregations, maintain a physical `summary_*` table updated cleanly via SQLite **`AFTER INSERT/UPDATE/DELETE` Triggers** or transactional service hooks.
- Run `PRAGMA optimize;` periodically (e.g., before closing long-lived connections) so the query planner maintains accurate index statistics.

---

## 4. Other Engines (MSSQL, Oracle, MongoDB, ClickHouse, Turso/LibSQL)

Whenever a project uses an engine outside the three playbooks above:
1. Run the **Mandatory Internet Research-First Protocol** ([`references/internet-research-protocol.md`](./internet-research-protocol.md)) against official vendor docs first.
2. Map equivalent native primitives before writing queries:
   - **SQL Server (MSSQL)**: Indexed Views (`WITH SCHEMABINDING`), Filtered Indexes, `INCLUDE` covering indexes, `CROSS APPLY` / `OUTER APPLY` (equivalent to `LATERAL JOIN`), `OFFSET/FETCH` vs Keyset, `READ_COMMITTED_SNAPSHOT ON`.
   - **MongoDB**: Compound indexes (ESR rule: **Equality -> Sort -> Range**), covered queries (`projection` without `_id`), embedded vs referenced schema based on read/write ratio, `$lookup` pipeline with indexed foreign fields, `$facet` / pre-aggregated materialized collections (`$merge`).
   - **ClickHouse**: `MergeTree` `ORDER BY` primary sorting key design, Materialized Views triggered on `INSERT`, `ReplacingMergeTree` / `AggregatingMergeTree` (not for OLTP row updates).
