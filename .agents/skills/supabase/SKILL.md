---
name: supabase
description: >-
  Comprehensive Supabase platform engineering skill covering Supabase Storage
  Buckets (private documents, public images, Signed URLs, Signed Upload URLs,
  storage.objects RLS, folder scoping, upsert INSERT+SELECT+UPDATE rule, TUS
  resumable uploads, S3 protocol, Image Transformations, DB path hygiene),
  Supabase Auth & @supabase/ssr (getClaims with Asymmetric JWTs, getUser vs
  getSession, app_metadata vs user_metadata, publishable/secret keys), RLS &
  Data API exposure, Edge Functions, Realtime, pg_cron/pgmq Queues, pgvector,
  IPv4 Supavisor pooler (port 6543), Keep-Alive CronJob, Supabase CLI, MCP
  (https://mcp.supabase.com/mcp), live changelog/docs verification, and local
  static auditing (scripts/supabase_audit.py). Use whenever building, securing,
  or debugging ANY Supabase feature, storage bucket, file/image upload, auth
  flow, RLS policy, Edge Function, Realtime channel, CLI migration, or MCP
  integration.
metadata:
  upstream: "supabase/agent-skills (MIT, v0.1.2)"
  hub_extensions: "Storage Buckets & Media, Auth/SSR 2025/2026, Platform & Pooler, supabase_audit.py"
---

# Supabase Platform & Storage (`supabase`)

> **Attribution & Scope**: Built on the official MIT-licensed [`supabase/agent-skills`](https://github.com/supabase/agent-skills) (`skills/supabase/SKILL.md` v0.1.2), extended for the Agentic AI Hub with deep **Supabase Storage Buckets** (documents, images, TUS resumable uploads, Signed URLs, Image Transformations, orphan cleanup), **Auth/SSR (`getClaims`/`getUser`)**, **Platform services** (Edge Functions, Realtime, `pg_cron`/`pgmq`, IPv4 pooler `6543`, Keep-Alive CronJob), and a zero-dependency local auditor (`scripts/supabase_audit.py`).

---

## 1. Progressive Disclosure: Load Only What Your Task Needs

| Task / Area | Reference / Tool to Load | Focus |
| :--- | :--- | :--- |
| **Storage Buckets (Documents, Images, Media)** | [`references/storage-buckets-and-media.md`](./references/storage-buckets-and-media.md) | Private vs Public buckets, `storage.objects` RLS, folder & org isolation, upsert `INSERT+SELECT+UPDATE` trap, MIME/size limits, Signed Upload URLs, TUS resumable (>6 MB), S3 protocol, Image Transformations, DB path hygiene & orphan cleanup |
| **Auth/SSR, RLS, Edge Functions, Realtime, Queues, Pooler** | [`references/platform-auth-edge-realtime.md`](./references/platform-auth-edge-realtime.md) | `@supabase/ssr` `getClaims()` vs `getUser()` vs `getSession()`, Asymmetric JWTs, `app_metadata` vs `user_metadata`, publishable/secret keys, Views/Functions security, Edge Functions, Realtime, `pg_cron`/`pgmq`, IPv4 pooler `6543` & Keep-Alive CronJob |
| **CLI, MCP Server, Schema Workflow & Freshness Check** | [`references/supabase-cli-mcp-freshness.md`](./references/supabase-cli-mcp-freshness.md) | `https://supabase.com/changelog.md`, `.md` doc fetch protocol, Declarative vs Imperative migrations (`db query`/`db advisors`/`db pull`), MCP `https://mcp.supabase.com/mcp`, pinned npm deps |
| **Automated Audit & Live Probes (Zero-Dependency)** | [`scripts/supabase_audit.py`](./scripts/supabase_audit.py) | Static scan for Storage/RLS/Auth/SSR/env/dep traps + live `check-changelog` and `check-mcp` probes |

---

## 2. Core Principles (Official Supabase Operating Discipline)

1. **Supabase changes frequently: verify against changelog and current docs before implementing.**
   - Do not rely on memory for Supabase function signatures, `config.toml` keys, or API conventions.
   - First inspect `https://supabase.com/changelog.md` (or run `python -B skills/supabase/scripts/supabase_audit.py check-changelog --breaking-only`), scan for `breaking-change` tags relevant to your task, and follow linked pages.
   - Fetch official docs via: (1) MCP `search_docs` tool, (2) appending `.md` to any `https://supabase.com/docs/...` URL, or (3) `search_web` targeting `supabase.com`.
2. **Verify your work after every change.**
   - Run a concrete test query, policy check (`supabase db advisors` / MCP `get_advisors`), or upload/download round-trip to confirm behavior. An unverified fix is incomplete.
3. **Recover from errors, do not loop.**
   - If an approach fails 2-3 times, stop and reconsider. Before diagnosing any Supabase REST/PostgREST/Postgres/Auth/Realtime/Edge/Storage error, fetch [`https://supabase.com/docs/guides/monitoring-and-debugging.md`](https://supabase.com/docs/guides/monitoring-and-debugging.md) and inspect Logs Explorer rather than guessing.
4. **Separate Data API Exposure from RLS.**
   - Depending on Data API settings, newly created SQL tables may not be automatically accessible via REST until `anon` / `authenticated` roles receive explicit `GRANT` privileges.
   - `GRANT` controls whether a table is reachable at all; **RLS controls which rows are visible**. Always enable RLS on every table in every exposed schema (`public` by default), and design policies around the real access model.
5. **Enforce the Supabase Security Checklist (Non-Negotiables):**
   - **Never authorize on `user_metadata` / `raw_user_meta_data`**: it is user-editable and appears in `auth.jwt()`. Store roles/permissions in `app_metadata` / `raw_app_meta_data` (or a server-controlled table).
   - **Never trust `auth.getSession()` on the server**: cookies can be spoofed. Use `auth.getClaims()` (local JWKS validation with Asymmetric JWTs) for route/layout gating, and `auth.getUser()` for high-stakes mutations (billing, password/email change, account deletion).
   - **Deleting a user does not invalidate existing access tokens**: revoke/sign out sessions first, keep JWT expiry short, and validate `session_id` against `auth.sessions` for sensitive operations.
   - **Never expose `service_role` or `sb_secret_` keys to browser clients**: use publishable keys (`sb_publishable_...`) on the frontend; never prefix secret keys with `NEXT_PUBLIC_`, `VITE_`, or `NUXT_PUBLIC_`.
   - **Use scoped Personal Access Tokens (PATs)** for Management API, CLI CI, and headless MCP instead of classic full-account tokens.
   - **Views bypass RLS by default**: use `CREATE VIEW ... WITH (security_invoker = true)` on Postgres 15+, or isolate views in a non-exposed schema.
   - **`auth.role()` is deprecated**: specify `TO authenticated` or `TO anon` directly on the policy. Also remember `TO authenticated` alone does not prevent BOLA/IDOR (and anonymous sign-ins also carry the `authenticated` role) - always combine with an ownership/membership predicate in `USING`.
   - **Wrap `auth.uid()` / `auth.jwt()` in `(select auth.uid())`**: enables Postgres initPlan caching instead of per-row function re-evaluation.
   - **`UPDATE` RLS policies require a `SELECT` policy AND both `USING` and `WITH CHECK`**: missing `SELECT` silently updates 0 rows; missing `WITH CHECK` lets users reassign `user_id` to someone else.
   - **Avoid `SECURITY DEFINER` in `public`**: Postgres grants `EXECUTE` to `PUBLIC` by default, turning any `public` `SECURITY DEFINER` function into an API-callable privilege escalation vector. Prefer `SECURITY INVOKER`; when `SECURITY DEFINER` is genuinely needed, place it in a private non-exposed schema, set `SET search_path = ''`, revoke `PUBLIC` execute, and verify `auth.uid()` inside the body.
   - **Storage `upsert: true` requires `INSERT` + `SELECT` + `UPDATE` policies on `storage.objects`**: granting only `INSERT` silently breaks file replacement.
   - **Pin Supabase package versions and commit lockfiles** (`@supabase/supabase-js`, `@supabase/ssr`, `supabase-py`).

---

## 3. Storage Bucket Quick Decision Matrix (Documents vs Images vs Large Files)

| Asset Category | Bucket Visibility | Upload Path & Protocol | Read / Delivery Strategy | Key Security & Hygiene Rules |
| :--- | :--- | :--- | :--- | :--- |
| **Sensitive Documents** (KTP, PDF, invoices, contracts, medical/HR files) | **Private** (`public = false`) | Direct client upload via RLS-protected path (`<uid>/...` or `<org_id>/...`) or backend-issued `createSignedUploadUrl` | Short-lived `createSignedUrl(path, 60..300)` generated after server authorization | Strict `allowed_mime_types` (e.g., `application/pdf`, `image/jpeg`, `image/png`) + `file_size_limit`; never rely on unguessable URLs in a public bucket |
| **Public Images & Media** (avatars, product photos, blog banners) | **Public** (`public = true`) | Authenticated/admin upload with `allowed_mime_types` (block raw `image/svg+xml` from untrusted users to prevent stored XSS!) | Public CDN URL + on-the-fly **Image Transformations** (`width`, `height`, `quality`, `resize`) with auto WebP/AVIF | Store canonical `bucket_id` + `storage_path` in Postgres; never pre-generate 5 duplicate thumbnail files unless offline static export is required |
| **Large Files (>6 MB up to 50 GB)** (videos, design packs, big PDFs, backups) | Private or Public per sensitivity | **TUS Resumable Upload** (`@tus/tus-js-client` / Uppy) directly to `https://<ref>.storage.supabase.co/storage/v1/upload/resumable` | Signed URL or CDN URL; S3 protocol for backend ETL/bulk jobs | Never proxy large uploads through Next.js/Vercel/Express serverless RAM; handle retries & chunk progress cleanly |
| **Replacing Existing Files** (`upsert: true`) | Private or Public | Upload with `{ upsert: true, contentType }` | Same path or versioned path (`<uid>/avatar-v2.webp`) for instant CDN cache busting | Ensure `storage.objects` has **`INSERT` + `SELECT` + `UPDATE`** policies; prefer versioned filenames on public CDN assets to avoid stale edge cache |

Full SQL policies, TypeScript snippets, TUS setup, and orphan cleanup workflows: read [`references/storage-buckets-and-media.md`](./references/storage-buckets-and-media.md).

---

## 4. Schema Migration Quick Rule (Avoid the `apply_migration` Trap)

1. **Declarative Schemas** (if `supabase/schemas/` exists or `config.toml` defines `schema_paths`): edit declarative files first, then generate and review the migration.
2. **Imperative Migrations**: iterate locally using `execute_sql` (MCP) or `supabase db query` (CLI v2.79.0+), NOT `apply_migration`. When finalized:
   - Run `supabase db advisors` (CLI v2.81.3+) or MCP `get_advisors` and resolve all security/performance findings.
   - Review the Security Checklist above (RLS, views, functions, storage).
   - Generate the migration via `supabase db pull <descriptive-name> --local --yes` (or scaffold hand-authored migrations with `supabase migration new <name>`).
   - Verify with `supabase migration list --local`.

---

## 5. Local Static Auditor & Live Probes (`scripts/supabase_audit.py`)

Run zero-dependency checks before shipping Supabase SQL migrations, Storage buckets, Auth/SSR code, or `package.json`:

```powershell
# Scan SQL migrations, Storage policies, app code (.ts/.tsx/.js), and package.json
python -B skills/supabase/scripts/supabase_audit.py scan path/to/project_or_supabase_dir
python -B skills/supabase/scripts/supabase_audit.py scan path/to/project_or_supabase_dir --json

# Check live Supabase changelog for recent updates or breaking changes
python -B skills/supabase/scripts/supabase_audit.py check-changelog --limit 10
python -B skills/supabase/scripts/supabase_audit.py check-changelog --breaking-only

# Verify Supabase MCP server reachability (HTTP 401 = server reachable, OAuth/PAT needed)
python -B skills/supabase/scripts/supabase_audit.py check-mcp
```

---

## 6. Zero-Overlap Routing Within the Agentic AI Hub

| Need | Primary Hub Skill / Rule | Boundary |
| :--- | :--- | :--- |
| **Supabase Storage Buckets** (documents/images/TUS/Signed URLs/Image Transformations), **Supabase Auth/`@supabase/ssr`**, **Storage & Data API RLS**, **Edge Functions**, **Realtime**, **`pg_cron`/`pgmq`**, **CLI/MCP** | **`supabase`** | Dedicated Supabase platform & storage specialist |
| Deep relational SQL optimization (`GET` anti-N+1, anti-Cartesian, `LATERAL JOIN`, Keyset pagination, Covering/Partial Indexes, Views/MVs/SPs/Triggers, `EXPLAIN ANALYZE`, MySQL/SQLite/ORM) | [`database-architect`](../database-architect/SKILL.md) | Engine-level SQL & multi-DB optimization; load BOTH `supabase` + `database-architect` when tuning heavy Postgres queries on Supabase |
| Express/Laravel 4-layer architecture, Redis atomic locking, Better Auth, Docker/CI | [`backend`](../backend/SKILL.md) | Application & API layer outside Supabase-managed platform primitives |
| Broad application security review (OWASP, IDOR, secret/PII audit log redaction) | [`defensive-security-review`](../defensive-security-review/SKILL.md) | Cross-stack threat modeling beyond Supabase-specific traps |
| Shuttle/MySQL project-specific governance (Zero-Direct-CRUD phpMyAdmin) | [`rules/20-database.md`](../../rules/20-database.md) | Local project rules take 100% precedence when active |
