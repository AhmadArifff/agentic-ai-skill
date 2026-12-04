#!/usr/bin/env python3
"""
Zero-dependency static auditor and live probe CLI for Supabase projects.

Checks SQL migrations, Storage bucket/object RLS policies, Auth/SSR code,
environment templates, and package.json pinning against official Supabase
security and storage best practices. Also provides live changelog and MCP
reachability probes using Python stdlib only.

Usage:
  python -B skills/supabase/scripts/supabase_audit.py scan <file_or_dir> [--json]
  python -B skills/supabase/scripts/supabase_audit.py check-changelog [--limit 15] [--breaking-only] [--json]
  python -B skills/supabase/scripts/supabase_audit.py check-mcp [--url https://mcp.supabase.com/mcp] [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable, List, Optional

SKIP_DIRS = {
    ".git",
    "node_modules",
    ".next",
    ".nuxt",
    "dist",
    "build",
    "coverage",
    "vendor",
    "__pycache__",
    ".venv",
    "venv",
    ".turbo",
}

SQL_EXTS = {".sql"}
APP_EXTS = {".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".vue", ".svelte"}
ENV_NAMES = {".env.example", ".env.local.example", ".env.sample", ".env.template"}

SERVER_INDICATORS_RE = re.compile(
    r"(@supabase/ssr|createServerClient|NextRequest|NextResponse|cookies\s*\(|headers\s*\(|getServerSideProps|defineEventHandler|export\s+async\s+function\s+(GET|POST|PUT|PATCH|DELETE|middleware))",
    re.IGNORECASE,
)


@dataclass
class Finding:
    rule_id: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFO
    file: str
    line: int
    message: str
    remediation: str


def strip_sql_comments(sql: str) -> str:
    # Preserve line count while masking comments so regexes ignore commented examples
    def mask_block(match: re.Match[str]) -> str:
        return "\n" * match.group(0).count("\n")

    no_block = re.sub(r"/\*[\s\S]*?\*/", mask_block, sql)
    return re.sub(r"--[^\n]*", "", no_block)


def line_number_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def split_sql_statements(cleaned_sql: str) -> List[tuple[int, str]]:
    """Split SQL into (start_line, statement_text) tuples outside simple quotes."""
    stmts: List[tuple[int, str]] = []
    start = 0
    in_single = False
    in_dollar = False
    i = 0
    n = len(cleaned_sql)
    while i < n:
        ch = cleaned_sql[i]
        if not in_single and ch == "$" and i + 1 < n and cleaned_sql[i + 1] == "$":
            in_dollar = not in_dollar
            i += 2
            continue
        if not in_dollar and ch == "'":
            if in_single and i + 1 < n and cleaned_sql[i + 1] == "'":
                i += 2
                continue
            in_single = not in_single
        elif not in_single and not in_dollar and ch == ";":
            raw_chunk = cleaned_sql[start:i]
            lead_ws = len(raw_chunk) - len(raw_chunk.lstrip())
            chunk = raw_chunk.strip()
            if chunk:
                stmts.append((line_number_at(cleaned_sql, start + lead_ws), chunk))
            start = i + 1
        i += 1
    raw_tail = cleaned_sql[start:]
    lead_ws = len(raw_tail) - len(raw_tail.lstrip())
    tail = raw_tail.strip()
    if tail:
        stmts.append((line_number_at(cleaned_sql, start + lead_ws), tail))
    return stmts


def audit_sql_file(path: Path, findings: List[Finding]) -> dict:
    """Audit a single .sql file and return cross-file storage policy stats."""
    raw = path.read_text(encoding="utf-8", errors="replace")
    cleaned = strip_sql_comments(raw)
    stmts = split_sql_statements(cleaned)
    rel = str(path)

    created_public_tables: dict[str, int] = {}
    rls_enabled_tables: set[str] = set()
    storage_ops_seen: set[str] = set()
    storage_insert_line: Optional[int] = None

    for start_line, stmt in stmts:
        low = stmt.lower()

        # Track CREATE TABLE public.<name>
        m_tbl = re.search(
            r"\bcreate\s+table\s+(?:if\s+not\s+exists\s+)?(?:public\.)?\"?([a-zA-Z_][a-zA-Z0-9_]*)\"?",
            low,
        )
        if m_tbl:
            # Skip explicitly non-public schema tables like private.foo or auth.foo
            if not re.search(
                r"\bcreate\s+table\s+(?:if\s+not\s+exists\s+)?(?!public\.)[a-zA-Z_][a-zA-Z0-9_]*\.",
                low,
            ):
                created_public_tables[m_tbl.group(1)] = start_line

        m_rls = re.search(
            r"\balter\s+table\s+(?:only\s+)?(?:public\.)?\"?([a-zA-Z_][a-zA-Z0-9_]*)\"?\s+enable\s+row\s+level\s+security\b",
            low,
        )
        if m_rls:
            rls_enabled_tables.add(m_rls.group(1))

        # SB-SQL-01: user_metadata in RLS / SQL authz
        if re.search(r"\b(raw_user_meta_data|user_metadata)\b", low) and (
            "create policy" in low or "auth.jwt()" in low
        ):
            findings.append(
                Finding(
                    rule_id="SB-SQL-01",
                    severity="HIGH",
                    file=rel,
                    line=start_line,
                    message="Authorization or RLS policy references user_metadata / raw_user_meta_data (user-editable!).",
                    remediation="Move roles/permissions into app_metadata (raw_app_meta_data) or a server-controlled membership table.",
                )
            )

        # SB-SQL-02: Deprecated auth.role()
        if re.search(r"\bauth\.role\s*\(\s*\)", low):
            findings.append(
                Finding(
                    rule_id="SB-SQL-02",
                    severity="HIGH",
                    file=rel,
                    line=start_line,
                    message="Deprecated auth.role() used in SQL/RLS policy (also breaks silently with anonymous sign-ins).",
                    remediation="Specify the target Postgres role via `TO authenticated` or `TO anon` plus an ownership predicate in USING.",
                )
            )

        # Policy-specific checks
        if re.search(r"\bcreate\s+policy\b", low):
            # SB-SQL-03: UPDATE policy missing WITH CHECK
            if re.search(r"\bfor\s+update\b", low) and not re.search(r"\bwith\s+check\b", low):
                findings.append(
                    Finding(
                        rule_id="SB-SQL-03",
                        severity="HIGH",
                        file=rel,
                        line=start_line,
                        message="UPDATE RLS policy is missing a WITH CHECK clause (user can reassign row ownership).",
                        remediation="Add both USING (...) and WITH CHECK (...) predicates to every FOR UPDATE policy.",
                    )
                )

            # SB-SQL-04: Bare auth.uid() / auth.jwt() without (select ...)
            if re.search(r"(?<!select\s)\bauth\.(uid|jwt)\s*\(\s*\)", low):
                # Exclude properly wrapped `( select auth.uid() )`
                if re.search(r"(?<!select\s)\bauth\.(uid|jwt)\s*\(\s*\)", re.sub(r"\(\s*select\s+auth\.(uid|jwt)\s*\(\s*\)\s*\)", "", low)):
                    findings.append(
                        Finding(
                            rule_id="SB-SQL-04",
                            severity="MEDIUM",
                            file=rel,
                            line=start_line,
                            message="Bare auth.uid() or auth.jwt() inside RLS policy evaluates once per row instead of using initPlan.",
                            remediation="Wrap the call as `(select auth.uid())` or `(select auth.jwt())` for 100x+ faster RLS evaluation.",
                        )
                    )

            # Track storage.objects policy operations
            if re.search(r"\bon\s+storage\.objects\b", low):
                m_for = re.search(r"\bfor\s+(select|insert|update|delete|all)\b", low)
                op = m_for.group(1) if m_for else "all"
                if op == "all":
                    storage_ops_seen.update({"select", "insert", "update", "delete"})
                else:
                    storage_ops_seen.add(op)
                    if op == "insert" and storage_insert_line is None:
                        storage_insert_line = start_line

        # SB-SQL-05: SECURITY DEFINER risks
        if re.search(r"\bsecurity\s+definer\b", low):
            in_public = bool(
                re.search(
                    r"\bcreate\s+(?:or\s+replace\s+)?function\s+(?:public\.|[a-zA-Z_][a-zA-Z0-9_]*\s*\()",
                    low,
                )
            )
            has_search_path = bool(re.search(r"\bset\s+search_path\s*=", low))
            if in_public or not has_search_path:
                reasons = []
                if in_public:
                    reasons.append("defined in exposed public schema (callable by PUBLIC/anon by default)")
                if not has_search_path:
                    reasons.append("missing SET search_path")
                findings.append(
                    Finding(
                        rule_id="SB-SQL-05",
                        severity="HIGH",
                        file=rel,
                        line=start_line,
                        message="SECURITY DEFINER function risk: " + "; ".join(reasons) + ".",
                        remediation="Prefer SECURITY INVOKER; if DEFINER is required, place in a non-exposed private schema, add `SET search_path = ''`, revoke PUBLIC execute, and verify auth.uid().",
                    )
                )

        # SB-SQL-06: CREATE VIEW without security_invoker
        if re.search(r"\bcreate\s+(?:or\s+replace\s+)?view\b", low) and "security_invoker" not in low:
            findings.append(
                Finding(
                    rule_id="SB-SQL-06",
                    severity="MEDIUM",
                    file=rel,
                    line=start_line,
                    message="CREATE VIEW omits `WITH (security_invoker = true)` and bypasses RLS by default.",
                    remediation="On Postgres 15+, add `WITH (security_invoker = true)` or isolate the view in a non-exposed private schema.",
                )
            )

        # SB-SQL-07: Direct SQL delete on storage.objects
        if re.search(r"\bdelete\s+from\s+storage\.objects\b", low):
            findings.append(
                Finding(
                    rule_id="SB-SQL-07",
                    severity="HIGH",
                    file=rel,
                    line=start_line,
                    message="Direct SQL `DELETE FROM storage.objects` leaves orphaned binary blobs in backing S3 storage.",
                    remediation="Delete storage files via Supabase Storage API (`supabase.storage.from(bucket).remove([...])`) or an async pgmq/Edge Function worker.",
                )
            )

        # SB-SQL-08a: Bucket insert missing MIME / size guardrails
        if re.search(r"\binsert\s+into\s+storage\.buckets\b", low):
            missing = []
            if "allowed_mime_types" not in low:
                missing.append("allowed_mime_types")
            if "file_size_limit" not in low:
                missing.append("file_size_limit")
            if missing:
                findings.append(
                    Finding(
                        rule_id="SB-SQL-08",
                        severity="MEDIUM",
                        file=rel,
                        line=start_line,
                        message="storage.buckets provisioning omits " + " and ".join(missing) + ".",
                        remediation="Explicitly set file_size_limit and a strict allowed_mime_types whitelist (avoid raw image/svg+xml in public user buckets).",
                    )
                )

    # SB-SQL-09: Created public tables without ENABLE ROW LEVEL SECURITY in same file
    for tbl, line in created_public_tables.items():
        if tbl not in rls_enabled_tables:
            findings.append(
                Finding(
                    rule_id="SB-SQL-09",
                    severity="MEDIUM",
                    file=rel,
                    line=line,
                    message=f"Table `public.{tbl}` created without `ENABLE ROW LEVEL SECURITY` in the same file.",
                    remediation=f"Add `ALTER TABLE public.{tbl} ENABLE ROW LEVEL SECURITY;` and explicit RLS policies before exposing via Data API.",
                )
            )

    return {
        "storage_ops": storage_ops_seen,
        "storage_insert_file": rel if storage_insert_line is not None else None,
        "storage_insert_line": storage_insert_line or 1,
    }


def audit_app_file(path: Path, findings: List[Finding]) -> dict:
    raw = path.read_text(encoding="utf-8", errors="replace")
    lines = raw.splitlines()
    rel = str(path)
    is_server_file = bool(SERVER_INDICATORS_RE.search(raw)) or any(
        part in {"api", "server", "actions", "middleware.ts", "middleware.js"}
        for part in path.parts
    )
    uses_storage_upsert = False
    upsert_line = 1

    for idx, line in enumerate(lines, start=1):
        # SB-APP-01: Client-exposed service_role / secret key
        if re.search(
            r"(NEXT_PUBLIC_|VITE_|NUXT_PUBLIC_|PUBLIC_)[A-Z0-9_]*(SERVICE_ROLE|SECRET_KEY)",
            line,
        ) or re.search(r"sb_secret_[A-Za-z0-9_\-]+", line):
            findings.append(
                Finding(
                    rule_id="SB-APP-01",
                    severity="CRITICAL",
                    file=rel,
                    line=idx,
                    message="Potential Supabase secret or service_role key exposed via public client prefix or hardcoded sb_secret_ literal.",
                    remediation="Use publishable keys (`sb_publishable_...`) on the frontend and keep secret/service_role keys strictly in server-only env vars.",
                )
            )

        # SB-APP-02: Server-side getSession() for auth
        if is_server_file and re.search(r"\.auth\.getSession\s*\(", line):
            findings.append(
                Finding(
                    rule_id="SB-APP-02",
                    severity="HIGH",
                    file=rel,
                    line=idx,
                    message="Server-side code calls `auth.getSession()`, which reads unverified cookies and can be spoofed.",
                    remediation="Use `supabase.auth.getClaims()` (fast local JWKS verification) for route protection or `supabase.auth.getUser()` for authoritative mutations.",
                )
            )

        # SB-APP-03: Signed URL with excessively long TTL (> 86400s = 24h)
        m_signed = re.search(r"createSignedUrl(?:s)?\s*\([^,]+,\s*([0-9_]+)", line)
        if m_signed:
            ttl = int(m_signed.group(1).replace("_", ""))
            if ttl > 86400:
                findings.append(
                    Finding(
                        rule_id="SB-APP-03",
                        severity="MEDIUM",
                        file=rel,
                        line=idx,
                        message=f"createSignedUrl uses a long TTL ({ttl}s > 24h), weakening Private Bucket protection.",
                        remediation="Use short-lived Signed URLs (60-300s) generated on demand after authorization instead of long-lived or persisted signed links.",
                    )
                )

        # SB-APP-04: Authorizing via user_metadata in JS/TS
        if re.search(
            r"user_metadata\??\.(role|roles|is_?admin|admin|permissions|org_?id|tenant_?id)\b",
            line,
            re.IGNORECASE,
        ):
            findings.append(
                Finding(
                    rule_id="SB-APP-04",
                    severity="HIGH",
                    file=rel,
                    line=idx,
                    message="App code reads authorization/role claim from user-editable `user_metadata`.",
                    remediation="Read authorization claims from `app_metadata` or query a server-controlled RBAC/membership table.",
                )
            )

        if re.search(r"upsert\s*:\s*true", line):
            uses_storage_upsert = True
            upsert_line = idx

    return {
        "uses_storage_upsert": uses_storage_upsert,
        "upsert_file": rel if uses_storage_upsert else None,
        "upsert_line": upsert_line,
    }


def audit_package_json(path: Path, findings: List[Finding]) -> None:
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="replace"))
    except json.JSONDecodeError:
        return
    rel = str(path)
    for section in ("dependencies", "devDependencies"):
        deps = data.get(section)
        if not isinstance(deps, dict):
            continue
        for pkg, ver in deps.items():
            if pkg.startswith("@supabase/") and isinstance(ver, str):
                if ver.startswith(("^", "~", "*", ">", "<")) or ver in {"latest", "next"}:
                    findings.append(
                        Finding(
                            rule_id="SB-DEP-01",
                            severity="LOW",
                            file=rel,
                            line=1,
                            message=f"Unpinned Supabase package `{pkg}: {ver}` in {section}.",
                            remediation="Pin exact `@supabase/*` versions (e.g., `2.x.y`) and commit lockfiles per Supabase npm security guidance.",
                        )
                    )


def iter_target_files(target: Path) -> Iterable[Path]:
    if target.is_file():
        yield target
        return
    for root, dirs, files in os.walk(target):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for fname in sorted(files):
            yield Path(root) / fname


def cmd_scan(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.exists():
        print(f"ERROR: Target path not found: {target}", file=sys.stderr)
        return 2

    findings: List[Finding] = []
    files_scanned = 0
    all_storage_ops: set[str] = set()
    first_storage_insert: Optional[tuple[str, int]] = None
    upsert_usage: Optional[tuple[str, int]] = None

    for fpath in iter_target_files(target):
        ext = fpath.suffix.lower()
        name = fpath.name
        if ext in SQL_EXTS:
            files_scanned += 1
            stats = audit_sql_file(fpath, findings)
            all_storage_ops.update(stats["storage_ops"])
            if stats["storage_insert_file"] and first_storage_insert is None:
                first_storage_insert = (stats["storage_insert_file"], stats["storage_insert_line"])
        elif ext in APP_EXTS or name in ENV_NAMES:
            files_scanned += 1
            app_stats = audit_app_file(fpath, findings)
            if app_stats["uses_storage_upsert"] and upsert_usage is None:
                upsert_usage = (app_stats["upsert_file"], app_stats["upsert_line"])
        elif name == "package.json":
            files_scanned += 1
            audit_package_json(fpath, findings)

    # Cross-file check: storage.objects has INSERT policy (or app uses upsert: true) without SELECT + UPDATE
    if "insert" in all_storage_ops:
        missing_ops = {"select", "update"} - all_storage_ops
        if missing_ops and first_storage_insert is not None:
            sev = "HIGH" if upsert_usage is not None else "MEDIUM"
            findings.append(
                Finding(
                    rule_id="SB-STG-01",
                    severity=sev,
                    file=first_storage_insert[0],
                    line=first_storage_insert[1],
                    message=(
                        "storage.objects defines INSERT policy but is missing "
                        + " + ".join(sorted(op.upper() for op in missing_ops))
                        + " policies; Storage `upsert: true` will fail."
                    ),
                    remediation="Add SELECT and UPDATE (with both USING and WITH CHECK) policies on storage.objects if file replacement/upsert is needed.",
                )
            )

    sev_rank = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3, "INFO": 4}
    findings.sort(key=lambda f: (sev_rank.get(f.severity, 9), f.file, f.line, f.rule_id))

    counts = {k: sum(1 for f in findings if f.severity == k) for k in sev_rank}
    summary = {
        "target": str(target),
        "files_scanned": files_scanned,
        "total_findings": len(findings),
        "counts": counts,
        "findings": [asdict(f) for f in findings],
    }

    if args.json:
        print(json.dumps(summary, indent=2))
    else:
        print(f"Supabase Audit Target : {target}")
        print(f"Files Scanned         : {files_scanned}")
        print(
            f"Findings              : {len(findings)} "
            f"(CRITICAL={counts['CRITICAL']}, HIGH={counts['HIGH']}, MEDIUM={counts['MEDIUM']}, LOW={counts['LOW']})"
        )
        if not findings:
            print("PASS: No Supabase security or Storage RLS traps detected.")
        else:
            print("-" * 72)
            for f in findings:
                print(f"[{f.severity}] {f.rule_id} @ {f.file}:{f.line}")
                print(f"  Issue: {f.message}")
                print(f"  Fix  : {f.remediation}")

    return 1 if (counts["CRITICAL"] > 0 or counts["HIGH"] > 0) else 0


def cmd_check_changelog(args: argparse.Namespace) -> int:
    url = args.url
    req = urllib.request.Request(url, headers={"User-Agent": "agentic-ai-supabase-audit/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            text = resp.read().decode("utf-8", errors="replace")
            status = resp.status
    except Exception as exc:
        out = {"url": url, "reachable": False, "error": str(exc)}
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            print(f"OFFLINE / ERROR fetching {url}: {exc}")
        return 1

    entries: List[dict] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or set(s) <= {"-", "=", "*"}:
            continue
        is_breaking = "breaking-change" in s.lower() or "breaking" in s.lower()
        # Match markdown links or bullet headings in changelog.md (skip top H1 title)
        if s == "# Supabase Changelog":
            continue
        if s.startswith(("-", "*", "#")) or "](" in s:
            if args.breaking_only and not is_breaking:
                continue
            entries.append({"entry": s[:220], "breaking": is_breaking})
            if len(entries) >= args.limit:
                break

    out = {
        "url": url,
        "http_status": status,
        "breaking_only": args.breaking_only,
        "count": len(entries),
        "entries": entries,
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"Supabase Changelog ({url}) - HTTP {status} | Showing {len(entries)} item(s)")
        for item in entries:
            tag = "[BREAKING] " if item["breaking"] else ""
            print(f"  {tag}{item['entry']}")
    return 0


def cmd_check_mcp(args: argparse.Namespace) -> int:
    url = args.url
    req = urllib.request.Request(url, headers={"User-Agent": "agentic-ai-supabase-audit/1.0"})
    http_status: Optional[int] = None
    note = ""
    reachable = False
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            http_status = resp.status
            reachable = True
            note = "Reachable"
    except urllib.error.HTTPError as err:
        http_status = err.code
        if err.code == 401:
            reachable = True
            note = "Expected HTTP 401 (server is UP; authenticate via OAuth 2.1 or scoped PAT)"
        elif err.code in {400, 405}:
            reachable = True
            note = f"Server responded HTTP {err.code} (reachable endpoint)"
        else:
            note = f"Unexpected HTTP {err.code}: {err.reason}"
    except Exception as exc:
        note = f"Connection failed: {exc}"

    out = {
        "url": url,
        "reachable": reachable,
        "http_status": http_status,
        "note": note,
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        state = "UP" if reachable else "DOWN"
        print(f"Supabase MCP Probe ({url}): {state} (HTTP {http_status}) - {note}")
    return 0 if reachable else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency static auditor and live probe CLI for Supabase projects."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="Scan SQL migrations, Storage RLS, Auth/SSR code, and package.json.")
    p_scan.add_argument("path", help="File or directory path to scan.")
    p_scan.add_argument("--json", action="store_true", help="Output structured JSON report.")
    p_scan.set_defaults(func=cmd_scan)

    p_cl = sub.add_parser("check-changelog", help="Fetch live https://supabase.com/changelog.md for recent/breaking updates.")
    p_cl.add_argument("--url", default="https://supabase.com/changelog.md", help="Changelog Markdown URL.")
    p_cl.add_argument("--limit", type=int, default=15, help="Maximum entries to print (default: 15).")
    p_cl.add_argument("--breaking-only", action="store_true", help="Filter to entries mentioning breaking changes.")
    p_cl.add_argument("--json", action="store_true", help="Output structured JSON.")
    p_cl.set_defaults(func=cmd_check_changelog)

    p_mcp = sub.add_parser("check-mcp", help="Check live reachability of Supabase MCP server (HTTP 401 expected).")
    p_mcp.add_argument("--url", default="https://mcp.supabase.com/mcp", help="Supabase MCP endpoint URL.")
    p_mcp.add_argument("--json", action="store_true", help="Output structured JSON.")
    p_mcp.set_defaults(func=cmd_check_mcp)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
