#!/usr/bin/env python3
"""
sql_audit.py - Zero-dependency static SQL, schema, and migration auditor.

Scans .sql files (queries, migrations, views, stored procedures, dumps) for common
performance, relational accuracy, and security anti-patterns across PostgreSQL,
MySQL/MariaDB, and SQLite.

Usage:
  python -B sql_audit.py path/to/file.sql
  python -B sql_audit.py path/to/migrations_dir --dialect postgres
  python -B sql_audit.py path/to/schema.sql --dialect mysql --json
"""

import argparse
import json
import re
import sys
from pathlib import Path

RULES = [
    {
        "id": "DB-PERF-01",
        "severity": "WARN",
        "dialects": {"all"},
        "pattern": re.compile(r"\bSELECT\s+\*\s+FROM\b", re.IGNORECASE),
        "title": "Unbounded SELECT * projection",
        "detail": "Fetches unnecessary columns, increases I/O/network payload, and prevents Index-Only Scans (covering indexes).",
        "fix": "List only the required columns explicitly (or verify intentional single-source View projection).",
    },
    {
        "id": "DB-PERF-02",
        "severity": "WARN",
        "dialects": {"all"},
        "pattern": re.compile(r"\bOFFSET\s+(\d+|\?|\$\d+)\b", re.IGNORECASE),
        "title": "OFFSET-based pagination detected",
        "detail": "Deep OFFSET scans and discards M+N rows (O(N)) and can skip/duplicate rows under concurrent writes.",
        "fix": "Switch to Keyset/Cursor pagination: WHERE (sort_col, id) < (?, ?) ORDER BY sort_col DESC, id DESC LIMIT N.",
    },
    {
        "id": "DB-PERF-03",
        "severity": "HIGH",
        "dialects": {"all"},
        "pattern": re.compile(
            r"\bWHERE\b[^\n;]*\b(DATE|YEAR|MONTH|LOWER|UPPER|COALESCE|TRIM|SUBSTR|SUBSTRING)\s*\(\s*[`\"\w.]+\s*\)\s*=",
            re.IGNORECASE,
        ),
        "title": "Non-sargable function applied to column in WHERE",
        "detail": "Wrapping an indexed column in DATE()/YEAR()/LOWER()/COALESCE() disables standard B-Tree index lookup.",
        "fix": "Rewrite as a sargable range (>= start AND < next_day) or add a matching functional/expression index.",
    },
    {
        "id": "DB-PERF-04",
        "severity": "WARN",
        "dialects": {"all"},
        "pattern": re.compile(r"\bLIKE\s+['\"]%[^'\"]+['\"]", re.IGNORECASE),
        "title": "Leading wildcard LIKE '%...'",
        "detail": "Leading '%' forces a full table/index scan on standard B-Tree indexes.",
        "fix": "Use Full-Text Search (tsvector+GIN / FULLTEXT / FTS5), pg_trgm GIN, or a reversed generated column for suffix search.",
    },
    {
        "id": "DB-PERF-05",
        "severity": "HIGH",
        "dialects": {"all"},
        "pattern": re.compile(r"\bORDER\s+BY\s+(RAND|RANDOM)\s*\(\s*\)", re.IGNORECASE),
        "title": "ORDER BY RAND()/RANDOM() full scan",
        "detail": "Evaluates a random value for every row and performs a full sort across the entire table.",
        "fix": "Sample random IDs in application code, use TABLESAMPLE (Postgres), or pre-assign random sort keys.",
    },
    {
        "id": "DB-ACC-01",
        "severity": "HIGH",
        "dialects": {"all"},
        "pattern": re.compile(
            r"\b(price|amount|total|saldo|balance|fee|tax|discount|subtotal|revenue|cost|tariff|nominal|rate)\w*\s+[`\"]?(FLOAT|DOUBLE|REAL)\b",
            re.IGNORECASE,
        ),
        "title": "Floating-point type used for monetary/financial column",
        "detail": "FLOAT/DOUBLE/REAL introduce binary rounding inaccuracies in financial sums and settlements.",
        "fix": "Use DECIMAL(19,4) / NUMERIC(15,2) or BIGINT minor units (cents/rupiah).",
    },
    {
        "id": "DB-SCHEMA-01",
        "severity": "WARN",
        "dialects": {"postgres", "all"},
        "pattern": re.compile(r"\bgen_random_uuid\s*\(\s*\)\s+PRIMARY\s+KEY\b", re.IGNORECASE),
        "title": "Random UUIDv4 as Primary Key",
        "detail": "Random UUIDv4 primary keys scatter B-Tree inserts, causing page splits and cache bloat at scale.",
        "fix": "Use BIGINT GENERATED ALWAYS AS IDENTITY or time-ordered UUIDv7 (native uuidv7() in PG 18 / pg_uuidv7).",
    },
    {
        "id": "DB-SCHEMA-02",
        "severity": "HIGH",
        "dialects": {"mysql", "all"},
        "pattern": re.compile(r"\bENGINE\s*=\s*MyISAM\b", re.IGNORECASE),
        "title": "Legacy MyISAM storage engine detected",
        "detail": "MyISAM lacks ACID transactions, row-level locking, and foreign key enforcement.",
        "fix": "Use ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci.",
    },
    {
        "id": "DB-SCHEMA-03",
        "severity": "WARN",
        "dialects": {"mysql", "all"},
        "pattern": re.compile(r"\bCHARSET\s*=\s*utf8(?!mb4)\b", re.IGNORECASE),
        "title": "Legacy 3-byte utf8 (utf8mb3) charset",
        "detail": "utf8mb3 rejects 4-byte Unicode characters (emojis, extended scripts) and is deprecated.",
        "fix": "Use utf8mb4 with utf8mb4_0900_ai_ci collation.",
    },
    {
        "id": "DB-SEC-01",
        "severity": "HIGH",
        "dialects": {"postgres", "all"},
        "pattern": re.compile(r"\bSECURITY\s+DEFINER\b", re.IGNORECASE),
        "title": "SECURITY DEFINER routine requires explicit search_path check",
        "detail": "SECURITY DEFINER functions without SET search_path are vulnerable to search_path hijacking.",
        "fix": "Verify SET search_path = public, pg_temp (or '') and explicit auth.uid() checks exist in the function definition.",
        "file_level_suppress": re.compile(r"\bSET\s+search_path\s*=", re.IGNORECASE),
    },
    {
        "id": "DB-SEC-02",
        "severity": "HIGH",
        "dialects": {"postgres", "all"},
        "pattern": re.compile(r"\bUSING\s*\(\s*auth\.uid\s*\(\s*\)", re.IGNORECASE),
        "title": "Unwrapped auth.uid() inside RLS policy",
        "detail": "Calling auth.uid() directly in RLS USING(...) evaluates per row instead of once per query.",
        "fix": "Wrap in initPlan scalar subquery: USING ((SELECT auth.uid()) = user_id).",
    },
    {
        "id": "DB-LOCK-01",
        "severity": "WARN",
        "dialects": {"postgres"},
        "pattern": re.compile(r"\bCREATE\s+(?:UNIQUE\s+)?INDEX\s+(?!CONCURRENTLY\b)", re.IGNORECASE),
        "title": "Non-concurrent CREATE INDEX in PostgreSQL",
        "detail": "Plain CREATE INDEX blocks concurrent writes (SHARE lock) on live production tables.",
        "fix": "Use CREATE INDEX CONCURRENTLY (outside a transaction block) for live production tables.",
    },
    {
        "id": "DB-DANGER-01",
        "severity": "HIGH",
        "dialects": {"all"},
        "pattern": re.compile(r"^\s*(?:DELETE\s+FROM|UPDATE)\s+[`\"\w.]+\s*(?:SET\s+[^;]+)?;\s*$", re.IGNORECASE),
        "title": "Potential UPDATE/DELETE without WHERE clause",
        "detail": "A mutation statement without a WHERE clause modifies or deletes every row in the table.",
        "fix": "Add an explicit, indexed WHERE clause and test with SELECT first.",
        "skip_if_line_matches": re.compile(r"\bWHERE\b", re.IGNORECASE),
    },
]


def detect_dialect(text: str) -> str:
    low = text.lower()
    if "pragma " in low or "without rowid" in low or "autoincrement" in low:
        return "sqlite"
    if "delimiter " in low or "engine=innodb" in low or "auto_increment" in low or "engine=myisam" in low:
        return "mysql"
    if "language plpgsql" in low or "create materialized view" in low or "generated always as identity" in low or "auth.uid()" in low:
        return "postgres"
    return "all"


def strip_sql_comments(line: str) -> str:
    # Strip single-line -- comments outside simple quotes
    idx = line.find("--")
    if idx != -1 and line[:idx].count("'") % 2 == 0:
        return line[:idx]
    return line


def audit_file(path: Path, forced_dialect: str) -> dict:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    dialect = detect_dialect(raw) if forced_dialect == "auto" else forced_dialect
    findings = []

    for lineno, orig_line in enumerate(raw.splitlines(), start=1):
        clean_line = strip_sql_comments(orig_line)
        if not clean_line.strip():
            continue
        for rule in RULES:
            if dialect != "all" and "all" not in rule["dialects"] and dialect not in rule["dialects"]:
                continue
            if rule.get("skip_if_line_matches") and rule["skip_if_line_matches"].search(clean_line):
                continue
            if rule["pattern"].search(clean_line):
                if rule.get("file_level_suppress") and rule["file_level_suppress"].search(raw):
                    continue
                findings.append({
                    "rule_id": rule["id"],
                    "severity": rule["severity"],
                    "line": lineno,
                    "title": rule["title"],
                    "snippet": clean_line.strip()[:120],
                    "detail": rule["detail"],
                    "fix": rule["fix"],
                })

    # File-level check for SQLite missing PRAGMA foreign_keys
    if dialect == "sqlite" and re.search(r"\bFOREIGN\s+KEY\b", raw, re.IGNORECASE):
        if not re.search(r"PRAGMA\s+foreign_keys\s*=\s*(ON|1)", raw, re.IGNORECASE):
            findings.append({
                "rule_id": "DB-SQLITE-01",
                "severity": "WARN",
                "line": 1,
                "title": "SQLite schema defines FOREIGN KEY without PRAGMA foreign_keys = ON",
                "snippet": "FOREIGN KEY detected in SQLite file",
                "detail": "SQLite disables foreign key enforcement by default on every new connection.",
                "fix": "Ensure PRAGMA foreign_keys = ON; and PRAGMA journal_mode = WAL; run on every DB connection.",
            })

    high_count = sum(1 for f in findings if f["severity"] == "HIGH")
    warn_count = sum(1 for f in findings if f["severity"] == "WARN")
    return {
        "file": str(path),
        "dialect": dialect,
        "high_count": high_count,
        "warn_count": warn_count,
        "findings": findings,
    }


def collect_sql_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target]
    return sorted(p for p in target.rglob("*.sql") if p.is_file())


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency static SQL, schema, and migration auditor.")
    parser.add_argument("target", help="SQL file or directory containing .sql files")
    parser.add_argument("--dialect", choices=["auto", "postgres", "mysql", "sqlite", "all"], default="auto")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any HIGH severity finding is detected")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    target = Path(args.target).resolve()
    if not target.exists():
        print(f"ERROR: Target path does not exist: {target}", file=sys.stderr)
        return 1

    files = collect_sql_files(target)
    if not files:
        print(f"No .sql files found under {target}")
        return 0

    reports = [audit_file(f, args.dialect) for f in files]
    total_high = sum(r["high_count"] for r in reports)
    total_warn = sum(r["warn_count"] for r in reports)

    summary = {
        "target": str(target),
        "files_scanned": len(reports),
        "total_high": total_high,
        "total_warn": total_warn,
        "status": "FAIL" if total_high > 0 else ("WARN" if total_warn > 0 else "PASS"),
        "reports": reports,
    }

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        print(f"SQL Audit ({summary['files_scanned']} file(s)) -> {summary['status']} | HIGH={total_high} | WARN={total_warn}")
        for r in reports:
            print(f"\nFile: {Path(r['file']).name} [dialect={r['dialect']}] (HIGH={r['high_count']}, WARN={r['warn_count']})")
            if not r["findings"]:
                print("  [PASS] No static anti-patterns detected.")
            for f in r["findings"]:
                print(f"  [{f['severity']}] {f['rule_id']} L{f['line']}: {f['title']}")
                print(f"         Code: {f['snippet']}")
                print(f"         Fix : {f['fix']}")

    if args.strict and total_high > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
