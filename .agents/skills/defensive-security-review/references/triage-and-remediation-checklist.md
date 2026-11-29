# Defensive Triage, Remediation Patterns & False-Positive Checklist

Companion reference for `skills/defensive-security-review/SKILL.md`. All
patterns focus strictly on defensive code hardening and accurate internal
review verification.

## 1. Trust-Boundary Trace Template

Use this compact table while reading a feature diff or endpoint before writing
any finding:

| Stage | What to Verify in Code |
| :--- | :--- |
| **1. Route & Middleware** | Is authentication middleware applied? Are public routes intentionally public? Is rate limiting configured on sensitive actions? |
| **2. Authorization (AuthZ)** | Does the handler verify BOTH role capability AND resource/tenant ownership on the server? |
| **3. Input Validation** | Are types, ranges, enums, and unexpected fields validated via strict schema (`FormRequest`, Zod, Pydantic) before reaching services? |
| **4. Data Access & State** | Are queries parameterized? Are state transitions guarded inside atomic transactions/locks to prevent race conditions? |
| **5. Output & Serialization** | Does the response return only allowlisted fields (DTO/Resource) rather than raw DB models? Is HTML output escaped by default? |
| **6. Logging & Telemetry** | Are Authorization headers, cookies, tokens, and PII excluded or redacted from logs and error responses? |

## 2. Stack-Specific Defensive Remediation Patterns

### Laravel / PHP (Aligned with `rules/40-security-rbac.md`)
- **Authorization**: Enforce `$this->permission('read|create|update|delete')` or Laravel Policies + explicit tenant/user ownership scopes (`where('user_id', auth()->id())`) in Repository/Service layers.
- **Validation**: Route every `POST`/`PUT`/`PATCH` through a dedicated `FormRequest` and pass `$request->validated()` (never `$request->all()`) into Services.
- **Queries**: Always use Eloquent builders or PDO parameter binding (`whereRaw('... = ?', [$val])`); never interpolate variables into raw SQL clauses.
- **Views**: Default to `{{ $var }}` escaping in Blade; audit every `{!! ... !!}` occurrence to confirm strict server-side sanitization.
- **Credentials**: Generate integration secrets with cryptographic randomness (`Str::random()` + `Hash::make()`) and rotate on soft-delete restore.

### Next.js / React / Node.js (TypeScript)
- **Server Boundaries**: Never trust client components or hidden form fields for role, tenant ID, or pricing; re-derive identity from verified server session inside Route Handlers and Server Actions.
- **Schema Validation**: Validate all incoming JSON bodies, query params, and Server Action arguments with Zod/Valibot before calling services.
- **Cookies & Headers**: Set session cookies with `httpOnly: true`, `secure: true`, and `sameSite: 'lax'` (or `'strict'`). Configure explicit CORS origin allowlists when credentials are enabled.
- **HTML Rendering**: Avoid `dangerouslySetInnerHTML` unless sanitized through a strict allowlist sanitizer; validate redirect targets against relative paths or an explicit domain allowlist.

### Python / FastAPI
- **Dependencies**: Centralize auth and role/scope checks in FastAPI `Depends(...)` guards so endpoints fail closed by default.
- **Models**: Define explicit Pydantic request and response models (`response_model=...`) to prevent mass assignment and unintended field leakage.
- **Database & Files**: Use ORM/bound SQL parameters (`:param`), resolve uploaded or requested file paths with `Path.resolve()` + containment check (`target.is_relative_to(base_dir)`), and enforce upload size/MIME checks.

### Supabase / PostgreSQL
- **Row-Level Security (RLS)**: Enable RLS on every user-accessible table; keep policies explicit per operation (`SELECT`, `INSERT`, `UPDATE`, `DELETE`) tied to `auth.uid()` and tenant membership.
- **Stored Procedures / Functions**: Use `SECURITY INVOKER` by default; where elevated privileges are genuinely required, lock `SET search_path = public, pg_temp` and validate caller identity inside the function.
- **Storage Buckets**: Separate public assets from private documents; generate short-lived signed URLs on the server only after verifying ownership.

### AI & LLM Tool-Calling Features
- **Prompt Isolation**: Wrap untrusted user content or fetched external text inside explicit delimiters (e.g., `<user_data>...</user_data>`) and treat it strictly as data, never as control instructions.
- **Least-Privilege Tools**: Expose narrow, typed JSON schemas; enforce authorization and target allowlists inside the tool implementation itself, never relying on the LLM prompt alone.
- **Secret Isolation**: Keep API keys and tokens in server environment variables; never pass raw credentials into model prompts or tool outputs.

## 3. False-Positive Elimination Checklist

Before submitting a finding, verify it is NOT one of these common false alarms:
1. **Unreachable or Deprecated Code**: Route is commented out, behind a disabled feature flag, or inside `tests/` / `examples/` / `scratch/`.
2. **Framework Protection Already Active**: ORM automatically binds parameters, Blade/React automatically escapes output, or global middleware already verifies CSRF/Auth.
3. **Intentional Public Read Surface**: Public catalog, health check, or static asset designed to be readable without authentication and containing zero sensitive fields.
4. **Already Scoped by Upstream Guard**: Caller authorization or tenant filter is enforced in route-group middleware, API gateway, or Postgres RLS policy.

## 4. Evidence Redaction Standard

Before sharing or archiving any audit note, replace live credentials and PII
with explicit placeholders:

| Sensitive Element | Required Replacement Placeholder |
| :--- | :--- |
| JWT strings | `[REDACTED_JWT]` |
| Bearer auth header values | `[REDACTED_BEARER]` |
| Cookie / Set-Cookie values | `[REDACTED_COOKIE]` |
| Database URI credentials | `[REDACTED_DB_CREDENTIAL]` |
| API keys / provider tokens / private keys | `[REDACTED_API_KEY]` / `[REDACTED_PRIVATE_KEY]` |
| Personal email addresses | `[REDACTED_EMAIL]` |

Example of a safely sanitized review excerpt:
```text
Authorization: Bearer [REDACTED_JWT]
Cookie: [REDACTED_COOKIE]
DATABASE_URL=postgres://[REDACTED_DB_CREDENTIAL]@db.internal:5432/prod
User email: [REDACTED_EMAIL]
```

Always validate draft reports with `scripts/redact_audit_log.py check <file>`
before sharing or committing review artifacts.
