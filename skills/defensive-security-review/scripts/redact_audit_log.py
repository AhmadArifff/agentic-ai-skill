#!/usr/bin/env python3
"""
Defensive audit report and log hygiene helper (zero third-party dependencies).

Detects and redacts accidental secrets, session tokens, credentials, and emails
from security review reports, logs, or markdown notes before sharing/archiving.

Subcommands:
  check   Scan a file and report line numbers + categories (never echoes raw secrets).
  redact  Produce a sanitized copy with sensitive values replaced by placeholders.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any


# Ordered from most specific to more general so replacements stay deterministic.
REDACTION_RULES: list[tuple[str, re.Pattern[str], str]] = [
    (
        "private_key_block",
        re.compile(
            r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z0-9 ]*PRIVATE KEY-----"
        ),
        "[REDACTED_PRIVATE_KEY]",
    ),
    (
        "jwt_token",
        re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b"),
        "[REDACTED_JWT]",
    ),
    (
        "bearer_header",
        re.compile(r"(?i)(\bAuthorization\s*:\s*Bearer\s+)([^\s\"'`]+)"),
        r"\1[REDACTED_BEARER]",
    ),
    (
        "cookie_header",
        re.compile(r"(?i)(\b(?:Set-)?Cookie\s*:\s*)([^\r\n]+)"),
        r"\1[REDACTED_COOKIE]",
    ),
    (
        "db_uri_credential",
        re.compile(
            r"\b((?:postgres(?:ql)?|mysql|mariadb|mongodb(?:\+srv)?|redis|amqp)://)([^:\s/@]+):([^@\s/]+)@"
        ),
        r"\1[REDACTED_DB_CREDENTIAL]@",
    ),
    (
        "provider_api_key",
        re.compile(
            r"\b(?:ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|AIza[0-9A-Za-z_-]{30,}|sk-[A-Za-z0-9_-]{20,}|xox[baprs]-[A-Za-z0-9-]{10,})\b"
        ),
        "[REDACTED_API_KEY]",
    ),
    (
        "generic_secret_assignment",
        re.compile(
            r"(?i)(\b(?:api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|db[_-]?password|jwt[_-]?secret)\s*[:=]\s*['\"]?)([^\s'\"`,;]{8,})(['\"]?)"
        ),
        r"\1[REDACTED_SECRET]\3",
    ),
    (
        "email_address",
        re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
        "[REDACTED_EMAIL]",
    ),
]


def _already_redacted(snippet: str) -> bool:
    return "[REDACTED_" in snippet


def scan_text(text: str, *, include_email: bool = True) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    for name, pattern, _replacement in REDACTION_RULES:
        if name == "email_address" and not include_email:
            continue
        for match in pattern.finditer(text):
            matched_str = match.group(0)
            if _already_redacted(matched_str):
                continue
            line_no = text.count("\n", 0, match.start()) + 1
            findings.append(
                {
                    "line": line_no,
                    "category": name,
                    "length": len(matched_str),
                }
            )
    findings.sort(key=lambda item: (item["line"], item["category"]))
    return findings


def redact_text(text: str, *, include_email: bool = True) -> tuple[str, dict[str, int]]:
    updated = text
    counts: dict[str, int] = {}
    for name, pattern, replacement in REDACTION_RULES:
        if name == "email_address" and not include_email:
            continue

        def _replace(m: re.Match[str]) -> str:
            if _already_redacted(m.group(0)):
                return m.group(0)
            counts[name] = counts.get(name, 0) + 1
            return m.expand(replacement)

        updated = pattern.sub(_replace, updated)
    return updated, counts


def cmd_check(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {target}"}, indent=2))
        return 2

    text = target.read_text(encoding="utf-8", errors="replace")
    findings = scan_text(text, include_email=not args.ignore_email)
    report = {
        "ok": len(findings) == 0,
        "path": str(target),
        "finding_count": len(findings),
        "findings": findings,
    }
    print(json.dumps(report, indent=2))
    return 0 if not findings else 1


def cmd_redact(args: argparse.Namespace) -> int:
    src = Path(args.path)
    if not src.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {src}"}, indent=2), file=sys.stderr)
        return 2

    text = src.read_text(encoding="utf-8", errors="replace")
    sanitized, counts = redact_text(text, include_email=not args.ignore_email)

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(sanitized, encoding="utf-8")
        summary = {
            "ok": True,
            "input": str(src),
            "output": str(out_path),
            "redactions": counts,
            "total_redacted": sum(counts.values()),
        }
        print(json.dumps(summary, indent=2))
    else:
        sys.stdout.write(sanitized)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="redact_audit_log.py",
        description="Defensive checker and redactor for secrets/PII in audit notes and logs.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_check = sub.add_parser("check", help="Scan a report or log for accidental secrets/PII.")
    p_check.add_argument("path", help="Path to text/markdown/log/json file to check")
    p_check.add_argument("--ignore-email", action="store_true", help="Do not flag email addresses")
    p_check.set_defaults(func=cmd_check)

    p_redact = sub.add_parser("redact", help="Create a redacted copy of an audit note or log.")
    p_redact.add_argument("path", help="Input file path")
    p_redact.add_argument("--output", "-o", default="", help="Output path (omit to print sanitized text to stdout)")
    p_redact.add_argument("--ignore-email", action="store_true", help="Leave email addresses unredacted")
    p_redact.set_defaults(func=cmd_redact)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
