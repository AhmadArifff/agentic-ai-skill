---
name: defensive-security-review
description: >-
  Purely defensive application security review, threat modeling, finding
  triage, remediation design, and audit evidence hygiene skill for reviewing
  codebases and architectures you own. Pairs with the security-engineer
  reviewer role and rules/40-security-rbac.md. Provides hypothesis-driven
  trust-boundary code analysis, a 7-Point Defensive Triage Gate to eliminate
  false positives, architecture-aligned secure refactoring guidance, and a
  zero-dependency Python helper (scripts/redact_audit_log.py) to detect and
  redact accidental secrets or PII in audit notes and logs. Strictly defensive:
  no offensive payloads, exploit chains, or unauthorized external probing.
---

# Defensive Security Review & Triage Reasoning

A structured, evidence-first defensive methodology for auditing codebases,
APIs, database policies, and AI tool integrations that you own and maintain.
Designed as the companion skill for [`01-roles/reviewers/security-engineer.md`](../../01-roles/reviewers/security-engineer.md)
and [`rules/40-security-rbac.md`](../../rules/40-security-rbac.md).

## 1. Strict Defensive Boundary

This skill is **defensive-only**:
- **In scope**: Reading and tracing your own source code, configuration, schema, middleware, and policies; architectural threat modeling (STRIDE / OWASP defense-in-depth); eliminating false positives before filing review feedback; designing minimal safe patches and unit/integration regression tests; sanitizing audit logs and review reports so secrets/PII are never leaked.
- **Out of scope**: Crafting exploit payloads, bypass chains, weaponized proof-of-concept scripts, offensive scanning/probing of external targets, or post-exploitation techniques. Every finding must be verified through code-path tracing, configuration inspection, or safe local unit/integration tests.

## 2. Zero-Overlap Routing

| Need | Primary Skill / Role | Boundary |
| :--- | :--- | :--- |
| Defensive code audit, trust-boundary review, security finding triage, patch design, secret/PII redaction of review docs | **`defensive-security-review`** + `security-engineer` | Authoritative defensive security reasoning and triage gate. |
| Functional testing, boundary tests, concurrency/race tests, E2E UI verification | `qa` / `playwright` | `qa` validates functional correctness and resilience; `defensive-security-review` audits access controls, data boundaries, and secrets hygiene. |
| Challenging architectural assumptions, detecting over-engineering or logical fallacies | `tech-critic` | `tech-critic` reviews architecture trade-offs after security sign-off. |
| Implementing backend endpoints, repositories, atomic locks, and migrations | `backend` | `backend` builds the code; `defensive-security-review` independently reviews it (No Self-Review). |
| Removing redundant AI comments without changing behavior | `antislop-code` | Comment hygiene only; does not perform security analysis. |

## 3. Pillar 1: Hypothesis-Driven Defensive Review

Do not dump generic security checklists without reading the actual code. Run a
4-step reasoning loop on the changed or targeted surface:

1. **Map Trust Boundaries**: Identify where untrusted data enters (HTTP params, JSON body, headers, webhooks, uploaded files, LLM user prompts, third-party API responses) and where sensitive actions occur (DB queries, file I/O, auth/session state, payment/ledger mutations, outbound requests, AI tool calls).
2. **Form a Concrete Hypothesis**: State one specific defensive question per boundary (example: "Does `POST /settlements/{id}/approve` verify both role permission and tenant ownership on the server before mutating status?").
3. **Trace the Full Code Path**: Read the actual route -> middleware -> validator -> controller -> service -> repository -> template/serializer path. Confirm framework defaults (auto-escaping, ORM binding, CSRF middleware, RLS policies) before assuming a defect exists.
4. **Separate Verified Defects from Hardening Notes**:
   - **Verified Defect**: Concrete missing or broken control proven by file + line trace.
   - **Defense-in-Depth Hardening**: Optional improvement where an upstream control already mitigates immediate risk.

### Core Defensive Domains to Inspect

1. **Authentication & Session Hygiene**:
   - Token storage (`HttpOnly`, `Secure`, `SameSite` cookies vs browser storage), short-lived access tokens, server-side revocation/rotation, constant-time secret comparison, and safe password hashing (`bcrypt`/`argon2`).
2. **Authorization & Tenant Isolation**:
   - Server-side permission and resource-ownership checks on every read and write path (never trust client-supplied `user_id`, `role`, or `price` fields); default-deny policy enforcement; consistent checks across web, API, and background jobs.
3. **Input Validation & Data Boundary Integrity**:
   - Strict allowlist schema validation (`FormRequest`, Zod, Pydantic) before business logic; parameterized DB queries (zero string interpolation in SQL); contextual output encoding; safe filename/path normalization; outbound URL allowlisting for server-side fetches.
4. **Secrets, Config & AI Tool Safety**:
   - Zero hardcoded credentials or default admin passwords; least-privilege DB/cloud/RLS permissions; strict CORS origin allowlists; for AI features, clear separation between system instructions and untrusted user data plus narrow, schema-validated tool permissions.

## 4. Pillar 2: 7-Point Defensive Triage & Remediation Gate

Before marking any finding as `rework` or `blocked-escalate`, run it through all
7 questions. Drop or downgrade findings that fail verification:

| # | Gate Question | Purpose |
| :---: | :--- | :--- |
| **Q1** | **Active Scope?** Is the file/route active in production or the current change (not dead code, archive, or local test fixture)? | Prevents noise from unreachable code. |
| **Q2** | **Code-Path Proven?** Can you cite exact file paths and line ranges showing the missing or misordered control? | Eliminates speculative AI hallucinations. |
| **Q3** | **Access Prerequisite?** What identity or condition is needed to reach this path (public, authenticated user, specific admin role, internal worker)? | Grounds realistic risk prioritization. |
| **Q4** | **Concrete Invariant Violated?** Which exact confidentiality, integrity, or availability rule breaks (e.g., cross-tenant read, unauthorized state transition, secret exposure)? | Keeps findings tied to real business impact. |
| **Q5** | **Existing Mitigations Checked?** Did you verify whether middleware, ORM binding, template escaping, DB constraints, or RLS already block the issue? | Prevents false positives and wasted rework. |
| **Q6** | **Minimal Safe Remediation?** Does the proposed patch fix the root cause cleanly without breaking existing contracts or bypassing project architecture (e.g., 4-layer separation)? | Ensures actionable engineering fixes. |
| **Q7** | **Regression Test Specified?** Can the fix be verified by an automated unit/integration test asserting unauthorized or malformed input is rejected? | Guarantees the fix stays locked in CI. |

### Severity Prioritization (Business-Impact Oriented)

- **Critical**: Immediate exposure of live secrets/credentials, unauthenticated unauthorized access to sensitive data or critical mutations, or direct injection into query/execution paths. Verdict: `blocked-escalate` (if live) or mandatory `rework`.
- **High**: Broken authorization or cross-tenant access for authenticated users, missing validation on financial/state-changing operations, or unsafe session handling. Verdict: `rework`.
- **Medium**: Defense-in-depth gaps with partial mitigation (e.g., overly broad CORS, missing rate limits on sensitive endpoints, missing secondary checks). Verdict: `rework` or tracked follow-up depending on release gate.
- **Low / Informational**: Hardening recommendations, missing security headers on low-sensitivity surfaces, or cleanup notes. Verdict: `approved` with non-blocking notes.

## 5. Pillar 3: Evidence Hygiene & Secret Redaction

Security reviews themselves can accidentally leak credentials or personal data
when snippets of logs, `.env` files, HTTP headers, or database rows are pasted
into review docs, PR comments, or chat transcripts.

Mandatory hygiene rules:
1. **Never paste raw secrets or PII** (API keys, JWTs, session cookies, passwords, DB URIs with passwords, customer emails/phones) into review reports or tickets.
2. **Cite locations, not sensitive values**: Reference `[file.ts](file:///...)` line ranges and describe the missing control; replace sample values with placeholders like `[REDACTED_TOKEN]`.
3. **Run the built-in redaction checker** before sharing or saving audit notes:

```powershell
# Check a draft security review or log file for accidental secrets/PII (exit 1 if found; never echoes raw values)
python skills/defensive-security-review/scripts/redact_audit_log.py check path/to/review-report.md

# Write a safely redacted copy before sharing or archiving
python skills/defensive-security-review/scripts/redact_audit_log.py redact path/to/raw-log.txt --output path/to/sanitized-log.txt
```

## 6. Output Alignment & References

- Emit review verdicts using the standardized structure in [`01-roles/reviewers/security-engineer.md`](../../01-roles/reviewers/security-engineer.md) (`approved`, `rework`, or `blocked-escalate`).
- Maintain strict **No Self-Review**: the engineer who writes a feature must not self-approve its security review.
- Read [`references/triage-and-remediation-checklist.md`](./references/triage-and-remediation-checklist.md) for stack-specific defensive refactoring patterns (Laravel, Next.js/Node, FastAPI/Python, Supabase RLS, AI tool schemas) and false-positive checks.
