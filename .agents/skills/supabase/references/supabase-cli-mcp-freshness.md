# Supabase CLI, MCP Server, Schema Workflows & Live Freshness Protocol

---

## 1. Mandatory Live Freshness Protocol (Internet Research-First)

Supabase ships breaking changes and new features frequently across CLI, Auth, Storage, Realtime, Edge Functions, and Postgres extensions. Always follow this order before coding:

1. **Check the Lightweight Changelog Index First**:
   - Fetch `https://supabase.com/changelog.md` (or run `python -B skills/supabase/scripts/supabase_audit.py check-changelog --breaking-only`).
   - Scan for `breaking-change` tags relevant to your task and follow any linked entry.
2. **Fetch Official Docs in Priority Order**:
   1. **Supabase MCP `search_docs`** (if connected - fastest, targeted snippets).
   2. **Markdown Doc URL Trick**: append `.md` to any Supabase docs URL to read clean Markdown directly:
      - Data API & RLS: `https://supabase.com/docs/guides/api/securing-your-api.md`
      - Product Security Index: `https://supabase.com/docs/guides/security/product-security.md`
      - npm Supply-Chain Security: `https://supabase.com/docs/guides/security/npm-security.md`
      - Personal Access Tokens & MCP Scopes: `https://supabase.com/docs/guides/platform/personal-access-tokens.md`
      - Monitoring & Debugging (MANDATORY before troubleshooting errors): `https://supabase.com/docs/guides/monitoring-and-debugging.md`
      - Storage Access Control & Uploads: `https://supabase.com/docs/guides/storage/security/access-control.md`, `https://supabase.com/docs/guides/storage/uploads/resumable-uploads.md`
   3. **`search_web` targeting `supabase.com`** when the exact URL path is unknown.
3. **Offline Honesty**: If network access is unavailable, state explicitly which Supabase CLI/SDK version assumptions could not be live-verified.

---

## 2. Supabase CLI Discipline & Known Gotchas

Always inspect commands with `--help` rather than guessing flags:
```bash
supabase --version
supabase --help
supabase <group> --help
supabase <group> <command> --help
```

### Known CLI Version & Token Gotchas
- `supabase db query` requires **CLI v2.79.0+** (fallback: MCP `execute_sql` or `psql`).
- `supabase db advisors` requires **CLI v2.81.3+** (fallback: MCP `get_advisors`).
- `supabase login` via browser creates a **classic token** with full account access across all organizations/projects.
- In CI, scripts, and agent automation, set `SUPABASE_ACCESS_TOKEN` to a **scoped Personal Access Token (PAT)** limited to the exact organization, project, and permissions required. Note that `SUPABASE_ACCESS_TOKEN` overrides saved browser login, while DB-password commands (`--password` / `SUPABASE_DB_PASSWORD`, e.g. `supabase db push`) are not restricted by PAT scopes.
- Never invent migration filenames manually. Use `supabase migration new <name>` for hand-authored imperative migrations.

---

## 3. Making & Committing Schema Changes

Check the project structure first to choose the right workflow:

### Option A: Declarative Schemas
Use when `supabase/schemas/` exists or `supabase/config.toml` sets `schema_paths`:
1. Edit desired state inside `supabase/schemas/*.sql` (do not start by hand-editing `supabase/migrations/`).
2. Generate the diff migration using the CLI (`supabase db diff -f <name>`), inspect the generated SQL carefully (especially destructive drops, RLS policies, and storage policies), and test locally.
3. Reference: `https://supabase.com/docs/guides/local-development/declarative-database-schemas.md`.

### Option B: Imperative Migrations
Use when the project uses standard `supabase/migrations/`:
1. **Iterate locally with `execute_sql` (MCP) or `supabase db query` (CLI)** - these do not pollute migration history.
2. **Do NOT use `apply_migration` to iterate locally**: it writes a migration history entry on every call, blocking clean diffs with `supabase db diff` / `supabase db pull`.
3. **Finalization Sequence**:
   - Run security & performance advisors: `supabase db advisors` (CLI v2.81.3+) or MCP `get_advisors`, and fix all flagged issues.
   - Run local static audit: `python -B skills/supabase/scripts/supabase_audit.py scan supabase/`.
   - Generate the migration: `supabase db pull <descriptive-name> --local --yes`.
   - Verify clean state: `supabase migration list --local`.

---

## 4. Supabase MCP Server (`https://mcp.supabase.com/mcp`)

Troubleshooting connection issues in strict order:
1. **Reachability check**:
   ```powershell
   python -B skills/supabase/scripts/supabase_audit.py check-mcp
   ```
   An HTTP **`401`** (no token sent) is **expected** and confirms the MCP server is online. Timeout or connection refused means network/service trouble.
2. **Verify `.mcp.json`**: ensure the workspace root `.mcp.json` points to `https://mcp.supabase.com/mcp`.
3. **Authenticate**:
   - Interactive agents use **OAuth 2.1** (complete the browser auth prompt and reload the session).
   - Headless CI / scripted environments pass a **scoped PAT** in `Authorization: Bearer <token>`.
4. **Scoped Token Permission Errors**: If an MCP tool fails with `"You do not have permission to perform this action"`, check the exact required scope in `https://supabase.com/docs/guides/platform/personal-access-tokens.md#mcp-tools`.

---

## 5. Supply-Chain & Dependency Pinning

Per Supabase npm security guidance (`https://supabase.com/docs/guides/security/npm-security.md`):
- Pin exact versions (`"@supabase/supabase-js": "2.x.y"`, `"@supabase/ssr": "0.x.y"`) rather than broad `^` / `*` / `latest` ranges in production apps.
- Commit lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `bun.lock`) and verify lockfile integrity in CI (`npm ci`, `pnpm install --frozen-lockfile`).
