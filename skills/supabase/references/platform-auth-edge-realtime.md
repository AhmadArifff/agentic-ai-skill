# Supabase Platform Guide: Auth/SSR, RLS, Edge Functions, Realtime, Queues & Pooler

This reference covers modern 2025/2026 Supabase platform patterns beyond raw SQL and Storage Buckets. Always verify fast-moving signatures against `https://supabase.com/changelog.md` or `<doc-url>.md`.

---

## 1. Auth & `@supabase/ssr`: `getSession()` vs `getClaims()` vs `getUser()`

Supabase supports **Asymmetric JWTs (`RS256` / `ES256`)** verified locally against the project's JWKS endpoint (`/auth/v1/.well-known/jwks.json`). Choose the right server auth call every time:

| Method | Network Call? | Safe on Server? | When to Use |
| :--- | :--- | :--- | :--- |
| **`supabase.auth.getSession()`** | No (reads cookies/storage) | **NO (Unsafe)** | Client-side browser components only (e.g., reading current token state). Never use in SSR, Middleware, Route Handlers, or Server Actions for authorization because cookies can be spoofed. |
| **`supabase.auth.getClaims()`** | **Local WebCrypto** (with Asymmetric JWTs; falls back to Auth API on legacy HS256) | **YES (Fast & Cryptographically Verified)** | **Preferred default** for protecting routes, Middleware, layouts, and reading verified `sub` / `app_metadata` claims with zero Auth-server latency. |
| **`supabase.auth.getUser()`** | **Always Yes** (hits Auth server) | **YES (Authoritative)** | High-stakes mutations where you must prove the user was not deleted, banned, or revoked moments ago (billing, payouts, password/email changes, deleting accounts, admin escalations). |

### Server-Side Auth Pattern (Next.js App Router / `@supabase/ssr`)
```ts
// Fast, cryptographically verified route guard (with Asymmetric JWTs)
const { data, error } = await supabase.auth.getClaims();
if (error || !data?.claims) {
  redirect('/login');
}
const userId = data.claims.sub;
const role = data.claims.app_metadata?.role; // NEVER read user_metadata for authz!

// Authoritative check for sensitive mutation (billing / account delete)
const { data: { user }, error: userErr } = await supabase.auth.getUser();
if (userErr || !user) {
  return NextResponse.json({ error: 'Unauthorized' }, { status: 401 });
}
```

### Auth & Key Security Non-Negotiables
1. **`app_metadata` vs `user_metadata`**: Users can mutate `user_metadata` (`raw_user_meta_data`) via `supabase.auth.updateUser()`. Never reference `user_metadata` in RLS policies or server RBAC checks. Store roles/tenants in `app_metadata` (`raw_app_meta_data`) or a dedicated Postgres membership table.
2. **Stale JWT Claims & User Deletion**:
   - Claims in `auth.jwt()` update only when the access token refreshes.
   - Deleting a user does NOT immediately invalidate an already-issued JWT until it expires. For critical apps, keep JWT expiry short, call `signOut` / revoke sessions before deletion, and validate `session_id` against `auth.sessions` for high-sensitivity endpoints.
3. **Publishable Keys vs Secret Keys**:
   - Prefer **Publishable keys (`sb_publishable_...`)** for public browser clients (legacy `anon` key only for compatibility).
   - Keep **Secret keys (`sb_secret_...`)** and legacy **`service_role`** strictly server-side. Never expose them in `NEXT_PUBLIC_*`, `VITE_*`, or `NUXT_PUBLIC_*` environment variables.
   - If storing tenant Supabase Secret / Service Role keys in an external database (e.g., multi-project cron/automation tools), encrypt at rest with **AES-256-GCM** (per `skills/backend/references/supabase-cronjob-guide.md`).

---

## 2. RLS, Data API Exposure, Views & Functions Security

1. **Data API Access (`GRANT`) vs RLS**:
   - Enabling RLS without policies denies all access to `anon`/`authenticated`.
   - Conversely, disabling automatic Data API exposure means new SQL tables need explicit `GRANT SELECT, INSERT, UPDATE, DELETE ON public.my_table TO authenticated;` plus RLS policies.
2. **Replace Deprecated `auth.role()`**:
   - Never write `using (auth.role() = 'authenticated')`. It is deprecated AND silently passes for anonymous sign-ins.
   - Always write `to authenticated` paired with an explicit ownership or tenant predicate:
     ```sql
     create policy "orders_select_own"
     on public.orders for select
     to authenticated
     using ((select auth.uid()) = user_id);
     ```
3. **`UPDATE` RLS Checklist**:
   - An `UPDATE` policy requires a matching `SELECT` policy (otherwise updates silently affect 0 rows).
   - Always specify **both `USING` and `WITH CHECK`** so a caller cannot modify a row's `user_id` or `org_id` to hijack/transfer ownership.
4. **Views (`security_invoker = true`)**:
   - Standard Postgres views execute as the view owner (bypassing RLS). Always create API-exposed views on Postgres 15+ with:
     ```sql
     create view public.v_user_documents
     with (security_invoker = true) as
     select id, bucket_id, storage_path, original_filename, created_at
     from public.documents
     where deleted_at is null;
     ```
5. **`SECURITY DEFINER` Functions**:
   - Default to `SECURITY INVOKER`. Never slap `SECURITY DEFINER` onto a function just to silence an RLS error.
   - When `SECURITY DEFINER` is genuinely needed (e.g., an internal helper checking org membership without recursive RLS):
     - Place it in a **non-exposed private schema** (e.g., `private.is_org_member(...)`), NOT `public`.
     - Add `set search_path = ''` and schema-qualify all table names (`public.organization_members`).
     - Revoke `PUBLIC` execute (`revoke all on function private.my_fn() from public;`) and grant only to specific needed roles.
     - Explicitly verify `(select auth.uid())` inside the function body and verify via `supabase db advisors`.

---

## 3. Edge Functions, Realtime, `pg_cron` / `pgmq` Queues & Vectors

### Edge Functions (Deno Runtime)
- Use Edge Functions for webhooks (Stripe/Midtrans/Biteship), third-party API calls, AI inference proxies, signed upload URL issuance, and async background consumers.
- Store secrets via `supabase secrets set KEY=value` (never hardcode in `supabase/functions/`).
- Return explicit CORS headers for browser-invoked functions and handle `OPTIONS` preflight requests.
- Keep Edge Functions short-lived; offload heavy or retryable jobs (emails, PDF generation, storage orphan deletion) to **`pgmq` Queues**.

### Realtime (Broadcast, Presence, Postgres Changes)
- **Postgres Changes**: Subscribe to DB row inserts/updates/deletes; respects RLS, but high write-fanout tables can strain single-threaded WAL authorization. Keep subscribed tables narrow and indexed.
- **Broadcast & Presence**: Prefer **Broadcast** (including Database Broadcast triggers) for high-frequency events (cursors, chat typing, live notifications) and **Presence** for online status.
- Protect private Realtime channels with Realtime Authorization (`realtime.messages` RLS policies) so users cannot subscribe to another tenant's channel.

### `pg_cron`, `pgmq` (Supabase Queues) & `pg_net`
- **`pg_cron`**: Schedule recurring SQL jobs inside Postgres (materialized view refresh, partition maintenance, daily rollups, invoking Edge Functions via `pg_net`).
- **`pgmq`**: Native transactional Postgres message queue for reliable at-least-once background processing (webhooks, document OCR/thumbnails, storage orphan cleanup) without needing an external broker.
- **pgvector**: For RAG/embeddings, index vector columns with **HNSW** (`vector_cosine_ops` / `halfvec` for 50% memory savings) and always combine with filtered metadata indexes or hybrid full-text (`tsvector`) + vector search (see `skills/database-architect` for query plan tuning).

---

## 4. Connection Pooling (IPv4 Port `6543`) & Free-Tier Keep-Alive

Consolidated from hub production patterns (`skills/backend/references/supabase-cronjob-guide.md`):

1. **Supavisor Connection Pooler vs Direct Connection**:
   - Direct Postgres connections (`db.<ref>.supabase.co:5432`) default to IPv6 on Supabase; serverless/CI/Node environments on IPv4-only networks hit `ENOTFOUND` unless using the **Supavisor Pooler** (`aws-0-<region>.pooler.supabase.com`).
   - **Transaction mode (port `6543`)**: Recommended for serverless apps (Vercel/Next.js/Prisma with `?pgbouncer=true&connection_limit=1`). Note: disable prepared statements in transaction pooler mode when required by the driver.
   - **Session mode (port `5432` on pooler host)**: Use for long-lived stateful connections, migrations (`DIRECT_URL` in Prisma), or commands needing prepared statements / session-level advisory locks.
2. **Free-Tier Auto-Pause Prevention (Keep-Alive CronJob)**:
   - Supabase Free-Tier projects auto-pause after 7 consecutive days of inactivity.
   - For staging/hobby Free-Tier apps that must remain awake, schedule an external cron (e.g., Vercel Cron or GitHub Actions every 2-3 days) that performs a tiny idempotent DML upsert/timestamp update on a dedicated `cronjob_keepalive` table (protected by secret/cron auth, never exposed publicly).
   - For production apps with SLAs, upgrade to Pro rather than relying on keep-alive pings.
