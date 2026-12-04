# Fast Relational `GET` Loading & ORM Optimization Guide

Comprehensive patterns for loading related data quickly **without sacrificing row or aggregation accuracy**.

---

## 1. Eliminating N+1 Queries & Cartesian Explosions

### Rule A: Never Join Two Independent 1-to-Many Relations in One Flat `JOIN`
Joining `orders` + `order_items` (10 rows) + `order_payments` (3 rows) produces `10 * 3 = 30` rows, which **silently multiplies `SUM(order_items.subtotal)` by 3x**!
- **Fix 1 (Batched Multi-Query / Eager Load)**: Fetch parent IDs first, then run 1 batched query per child relation (`WHERE order_id = ANY($1)` in Postgres or `WHERE order_id IN (...)` chunked at 500-1,000 IDs in MySQL).
- **Fix 2 (Pre-Aggregated Subquery / CTE / `LATERAL`)**: Aggregate each child table per `order_id` BEFORE joining to `orders`:
  ```sql
  WITH item_totals AS (
    SELECT order_id, COUNT(*) AS item_count, SUM(subtotal) AS items_total
    FROM order_items
    WHERE order_id = ANY($1::bigint[])
    GROUP BY order_id
  ),
  payment_totals AS (
    SELECT order_id, SUM(amount) AS paid_total
    FROM order_payments
    WHERE order_id = ANY($1::bigint[]) AND status = 'settled'
    GROUP BY order_id
  )
  SELECT o.id, o.code, COALESCE(i.item_count, 0) AS item_count,
         COALESCE(i.items_total, 0) AS items_total,
         COALESCE(p.paid_total, 0) AS paid_total
  FROM orders o
  LEFT JOIN item_totals i ON i.order_id = o.id
  LEFT JOIN payment_totals p ON p.order_id = o.id
  WHERE o.id = ANY($1::bigint[]);
  ```

### Rule B: Top-N Latest Child Per Parent (`LATERAL JOIN` vs Window Function)
When loading 50 parents + each parent's **latest 1-3 child rows** (e.g., latest status log, latest price, latest comment):
- **PostgreSQL & MySQL 8.0.14+ (`LATERAL JOIN`, fastest when composite index `(parent_id, created_at DESC)` exists)**:
  ```sql
  -- Index required: CREATE INDEX idx_logs_order_created ON order_logs (order_id, created_at DESC);
  SELECT o.id, o.code, latest.status, latest.created_at
  FROM orders o
  LEFT JOIN LATERAL (
    SELECT l.status, l.created_at
    FROM order_logs l
    WHERE l.order_id = o.id
    ORDER BY l.created_at DESC
    LIMIT 1
  ) latest ON TRUE
  WHERE o.customer_id = 42
  ORDER BY o.created_at DESC
  LIMIT 20;
  ```
- **SQLite / Older Engines (Window Function CTE)**:
  ```sql
  WITH ranked AS (
    SELECT order_id, status, created_at,
           ROW_NUMBER() OVER (PARTITION BY order_id ORDER BY created_at DESC) AS rn
    FROM order_logs
    WHERE order_id IN (101, 102, 103)
  )
  SELECT o.id, o.code, r.status, r.created_at
  FROM orders o
  LEFT JOIN ranked r ON r.order_id = o.id AND r.rn = 1
  WHERE o.id IN (101, 102, 103);
  ```

---

## 2. Keyset (Cursor) Pagination vs `OFFSET`

`LIMIT 20 OFFSET 100000` forces the database to read and discard 100,000 rows ($O(N)$) and causes **duplicate or skipped rows** if new records are inserted while paginating!

**Modern Keyset Pagination ($O(\log N)$ + Snapshot-Consistent Ordering)**:
```sql
-- Composite index MUST match sort direction + tie-breaker PK:
-- CREATE INDEX idx_orders_created_id ON orders (created_at DESC, id DESC);

SELECT id, code, total_amount, created_at
FROM orders
WHERE (created_at, id) < ('2026-12-01 10:00:00', 984512)
ORDER BY created_at DESC, id DESC
LIMIT 20;
```
- **Accuracy Bonus**: Including unique tie-breaker `id` guarantees deterministic ordering with zero skipped or duplicated rows even when multiple records share the exact same `created_at` timestamp.
- **When `OFFSET` is still acceptable**: Small admin lookup tables (< 5,000 rows) or numbered jump-to-page UI where users explicitly need page 7 AND total rows are bounded by narrow date/tenant filters. If counting total rows on massive tables, avoid running `SELECT COUNT(*)` on every page scroll unless required; use `LIMIT N + 1` to compute `hasNextPage` instantly.

---

## 3. Non-Sargable Predicate Rewrites (Making Indexes Work)

| Slow (Kills Index -> Full Scan) | Fast (Sargable -> Index Range Scan) |
| :--- | :--- |
| `WHERE DATE(created_at) = '2026-12-01'` | `WHERE created_at >= '2026-12-01 00:00:00' AND created_at < '2026-12-02 00:00:00'` |
| `WHERE YEAR(created_at) = 2026` | `WHERE created_at >= '2026-01-01' AND created_at < '2027-01-01'` |
| `WHERE LOWER(email) = 'a@b.com'` | Use case-insensitive collation / `citext` OR Functional Index `ON users ((LOWER(email)))` |
| `WHERE phone = 08123456` (on `VARCHAR` col) | `WHERE phone = '08123456'` (exact matching type avoids implicit cast) |
| `WHERE name LIKE '%jakarta%'` | Full-Text Search (`tsvector` + GIN in PG / `FULLTEXT` in MySQL / `FTS5` in SQLite) or `pg_trgm` GIN |
| `WHERE a = 1 OR b = 2` (different indexes) | `UNION ALL` (if disjoint) or verify Bitmap Index Scan in `EXPLAIN ANALYZE` |
| `WHERE COALESCE(status, 'pending') = 'pending'` | `WHERE status = 'pending' OR status IS NULL` (or make column `NOT NULL DEFAULT 'pending'`) |

---

## 4. ORM & Framework Relational Loading Playbooks

### A. Laravel Eloquent (PHP)
1. **Enable N+1 Protection in Non-Production**: `Model::preventLazyLoading(! app()->isProduction());` in `AppServiceProvider`.
2. **Eager Load With Explicit Columns (Always Include FK & PK!)**:
   ```php
   $tickets = TicketTransaction::query()
       ->select(['id', 'code', 'customer_id', 'route_id', 'total_amount', 'created_at'])
       ->with([
           'customer:id,name,phone',
           'route:id,origin_city_id,destination_city_id,name',
       ])
       ->where('departure_date', $date)
       ->orderByDesc('id')
       ->cursorPaginate(25);
   ```
3. **Avoid Re-Querying Loaded Relations**: Use `$model->loadMissing(['items:id,order_id,price'])` inside Services.
4. **Latest Child Without Loading History**: Use `hasOne(...)->latestOfMany()` or `addSelect(['latest_status' => ...])`.
5. **View Anti-Double-Join Rule**: Before calling `DB::table('v_manifest')->leftJoin(...)`, inspect the SQL dump of `v_manifest` to verify the table is NOT already joined inside the View! Also preserve any `ORDER BY` contract defined by a Stored Procedure (`sp_...`).

### B. Prisma ORM (TypeScript / Node.js)
1. **Single-Query `relationJoins`** (PostgreSQL/MySQL when enabled in schema `previewFeatures` or core): collapses multi-level `include`/`select` into SQL `LEFT JOIN` / lateral subqueries.
2. **Always Pair With `select` + Cursor Pagination**:
   ```typescript
   const rows = await prisma.order.findMany({
     take: 21, // +1 to detect hasNextPage without COUNT(*)
     ...(cursorId ? { skip: 1, cursor: { id: cursorId } } : {}),
     orderBy: [{ createdAt: 'desc' }, { id: 'desc' }],
     select: {
       id: true,
       code: true,
       totalAmount: true,
       customer: { select: { id: true, name: true } },
       items: {
         where: { active: true },
         select: { id: true, sku: true, qty: true, unitPrice: true },
       },
     },
   });
   ```
3. **Complex Reporting / Materialized Views / Stored Procedures**: Use typed `$queryRaw` (with tagged template `Prisma.sql` parameterized queries, NEVER `$queryRawUnsafe`) inside Repository layer.

### C. Drizzle ORM (TypeScript)
- Prefer `db.query.orders.findMany({ limit: 20, columns: { id: true, code: true }, with: { items: { columns: { id: true, qty: true } } } })` with explicit `columns` projection, or SQL-native `db.select({...}).from(orders).leftJoin(...)` for custom CTEs/Window Functions.
- Always index every foreign key column referenced in `relations(...)` (SQL does not auto-index FKs in PostgreSQL or SQLite!).

### D. SQLAlchemy 2.0 (Python)
- Use `selectinload(Parent.children)` for **1-to-Many** (batched `IN`, avoids Cartesian bloat) and `joinedload(Child.parent)` for **Many-to-1 / 1-to-1** (single `LEFT OUTER JOIN`), plus `load_only(...)` to narrow projected columns.
- Enable `lazy="raise"` on performance-critical relationships so accidental N+1 fails loudly during tests.
