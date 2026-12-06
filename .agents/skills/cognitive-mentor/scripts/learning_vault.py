#!/usr/bin/env python3
"""
Zero-dependency Personal Learning Vault CLI (Anti-Forgetfulness External Memory).

Stores structured 4-Pillar Reasoning + Memory Anchor notes in a global Markdown
file (~/.gemini/config/learning-vault.md by default) so knowledge stays
accessible across every project without polluting client Git repositories.

Usage:
  python -B skills/cognitive-mentor/scripts/learning_vault.py init [--vault PATH]
  python -B skills/cognitive-mentor/scripts/learning_vault.py add --topic "..." --domain "..." --problem "..." --why "..." --how "..." --solution "..." --remember "a; b; c" [--analogy "..."] [--tags "x,y"] [--vault PATH]
  python -B skills/cognitive-mentor/scripts/learning_vault.py search <query> [--vault PATH] [--json]
  python -B skills/cognitive-mentor/scripts/learning_vault.py list [--domain <filter>] [--limit 20] [--vault PATH] [--json]
  python -B skills/cognitive-mentor/scripts/learning_vault.py review [--limit 5] [--vault PATH] [--json]
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional

VAULT_HEADER = """# Personal Learning Vault (Global Anti-Forgetfulness Second Brain)

Catatan ringkas 4-Pilar Reasoning & Inti Ingatan lintas proyek (Software, DevOps, AI, Sains, Pasar, Kreator).
Dikelola oleh `skills/cognitive-mentor/scripts/learning_vault.py` dan dapat dibaca di proyek mana pun.

---
"""


@dataclass
class VaultEntry:
    date: str
    domain: str
    topic: str
    tags: List[str]
    problem: str
    why: str
    how: str
    analogy: str
    solution: str
    remember: List[str]


def default_vault_path() -> Path:
    return Path.home() / ".gemini" / "config" / "learning-vault.md"


def resolve_vault(override: Optional[str]) -> Path:
    return Path(override).expanduser() if override else default_vault_path()


def ensure_vault(vault_path: Path) -> bool:
    """Create vault file with header if missing. Returns True if newly created."""
    if vault_path.is_file():
        return False
    vault_path.parent.mkdir(parents=True, exist_ok=True)
    vault_path.write_text(VAULT_HEADER, encoding="utf-8")
    return True


def parse_vault(vault_path: Path) -> List[VaultEntry]:
    if not vault_path.is_file():
        return []
    text = vault_path.read_text(encoding="utf-8", errors="replace")
    blocks = re.split(r"(?m)^## \[", text)
    entries: List[VaultEntry] = []

    for block in blocks[1:]:
        lines = block.splitlines()
        if not lines:
            continue
        header_line = lines[0].strip()
        # Format: YYYY-MM-DD] [domain] Topic Title
        m = re.match(r"^(\d{4}-\d{2}-\d{2})\]\s+\[([^\]]+)\]\s+(.+)$", header_line)
        if not m:
            continue
        date_str, domain, topic = m.group(1), m.group(2).strip(), m.group(3).strip()
        tags: List[str] = []
        problem = why = how = analogy = solution = ""
        remember: List[str] = []
        in_remember = False

        for raw in lines[1:]:
            line = raw.strip()
            if line == "---":
                break
            if line.startswith("- **Tags**:"):
                in_remember = False
                tag_str = line.split(":", 1)[1].strip()
                tags = [t.strip(" `") for t in tag_str.split(",") if t.strip(" `")]
            elif line.startswith("- **Apa Masalahnya**:"):
                in_remember = False
                problem = line.split(":", 1)[1].strip()
            elif line.startswith("- **Kenapa**:"):
                in_remember = False
                why = line.split(":", 1)[1].strip()
            elif line.startswith("- **Bagaimana**:"):
                in_remember = False
                how = line.split(":", 1)[1].strip()
            elif line.startswith("- **Analogi**:"):
                in_remember = False
                analogy = line.split(":", 1)[1].strip()
            elif line.startswith("- **Solusi**:"):
                in_remember = False
                solution = line.split(":", 1)[1].strip()
            elif line.startswith("- **Inti Ingatan**:"):
                in_remember = True
            elif in_remember and line.startswith("- "):
                remember.append(line[2:].strip())

        entries.append(
            VaultEntry(
                date=date_str,
                domain=domain,
                topic=topic,
                tags=tags,
                problem=problem,
                why=why,
                how=how,
                analogy=analogy,
                solution=solution,
                remember=remember,
            )
        )
    return entries


def cmd_init(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    created = ensure_vault(vault)
    status = "CREATED" if created else "ALREADY_EXISTS"
    print(f"Learning Vault ({status}): {vault}")
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    ensure_vault(vault)

    today = dt.date.today().isoformat()
    domain = args.domain.strip().lower()
    topic = args.topic.strip()
    tags = [t.strip() for t in (args.tags or "").split(",") if t.strip()]
    remember_items = [r.strip() for r in args.remember.split(";") if r.strip()]
    if not remember_items:
        remember_items = [args.solution.strip()]

    lines = [
        "",
        f"## [{today}] [{domain}] {topic}",
    ]
    if tags:
        lines.append("- **Tags**: " + ", ".join(f"`{t}`" for t in tags))
    lines.append(f"- **Apa Masalahnya**: {args.problem.strip()}")
    lines.append(f"- **Kenapa**: {args.why.strip()}")
    lines.append(f"- **Bagaimana**: {args.how.strip()}")
    if args.analogy:
        lines.append(f"- **Analogi**: {args.analogy.strip()}")
    lines.append(f"- **Solusi**: {args.solution.strip()}")
    lines.append("- **Inti Ingatan**:")
    for item in remember_items:
        lines.append(f"  - {item}")
    lines.append("")
    lines.append("---")
    lines.append("")

    with vault.open("a", encoding="utf-8") as fh:
        fh.write("\n".join(lines))

    print(f"SAVED [{domain}] {topic} -> {vault}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    entries = list(reversed(parse_vault(vault)))
    if args.domain:
        d = args.domain.strip().lower()
        entries = [e for e in entries if d in e.domain.lower()]
    total = len(entries)
    shown = entries[: args.limit] if args.limit > 0 else entries

    if args.json:
        print(
            json.dumps(
                {"vault": str(vault), "total": total, "shown": len(shown), "entries": [asdict(e) for e in shown]},
                indent=2,
                ensure_ascii=False,
            )
        )
    else:
        print(f"Personal Learning Vault ({len(shown)}/{total}) @ {vault}")
        if not shown:
            print("  (belum ada catatan; tambahkan dengan subcommand `add`)")
        for e in shown:
            tag_part = f" [{', '.join(e.tags)}]" if e.tags else ""
            print(f"  - {e.date} | [{e.domain}] {e.topic}{tag_part}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    q = args.query.strip().lower()
    entries = list(reversed(parse_vault(vault)))
    hits = []
    for e in entries:
        haystack = " ".join(
            [e.domain, e.topic, " ".join(e.tags), e.problem, e.why, e.how, e.analogy, e.solution, " ".join(e.remember)]
        ).lower()
        if q in haystack:
            hits.append(e)

    if args.json:
        print(json.dumps({"query": args.query, "count": len(hits), "matches": [asdict(e) for e in hits]}, indent=2, ensure_ascii=False))
    else:
        print(f"Search '{args.query}': {len(hits)} match(es) in {vault}")
        for e in hits:
            print(f"\n[{e.date}] [{e.domain}] {e.topic}")
            if e.analogy:
                print(f"  Analogi : {e.analogy}")
            print(f"  Solusi  : {e.solution}")
            if e.remember:
                print("  Ingat   : " + " | ".join(e.remember))
    return 0 if hits else 1


def cmd_review(args: argparse.Namespace) -> int:
    vault = resolve_vault(args.vault)
    entries = list(reversed(parse_vault(vault)))
    shown = entries[: args.limit] if args.limit > 0 else entries

    if args.json:
        cards = [
            {"date": e.date, "domain": e.domain, "topic": e.topic, "analogy": e.analogy, "remember": e.remember}
            for e in shown
        ]
        print(json.dumps({"vault": str(vault), "count": len(cards), "flashcards": cards}, indent=2, ensure_ascii=False))
    else:
        print(f"60-Second Memory Anchor Review ({len(shown)} latest cards)")
        print("-" * 64)
        if not shown:
            print("Belum ada kartu ingatan di vault.")
        for idx, e in enumerate(shown, start=1):
            print(f"{idx}. [{e.domain}] {e.topic} ({e.date})")
            if e.analogy:
                print(f"   Analogi: {e.analogy}")
            for pt in e.remember:
                print(f"   * {pt}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency Personal Learning Vault CLI (~/.gemini/config/learning-vault.md)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Initialize the global Personal Learning Vault file if missing.")
    p_init.add_argument("--vault", default=None, help="Override vault Markdown path.")
    p_init.set_defaults(func=cmd_init)

    p_add = sub.add_parser("add", help="Append a new 4-Pillar + Memory Anchor note.")
    p_add.add_argument("--topic", required=True, help="Short topic title.")
    p_add.add_argument("--domain", required=True, help="Domain tag (e.g. devops, backend, ui, crypto, forex, science, creator).")
    p_add.add_argument("--problem", required=True, help="Apa masalahnya?")
    p_add.add_argument("--why", required=True, help="Kenapa terjadi / kenapa pilih pendekatan ini?")
    p_add.add_argument("--how", required=True, help="Bagaimana cara kerjanya?")
    p_add.add_argument("--solution", required=True, help="Solusi konkret.")
    p_add.add_argument("--remember", required=True, help="Semicolon-separated memory anchors (e.g. 'poin 1; poin 2; poin 3').")
    p_add.add_argument("--analogy", default="", help="Optional everyday analogy.")
    p_add.add_argument("--tags", default="", help="Comma-separated search tags.")
    p_add.add_argument("--vault", default=None, help="Override vault Markdown path.")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List saved learning notes newest-first.")
    p_list.add_argument("--domain", default=None, help="Filter by domain substring.")
    p_list.add_argument("--limit", type=int, default=20, help="Max entries to show (default: 20).")
    p_list.add_argument("--vault", default=None, help="Override vault Markdown path.")
    p_list.add_argument("--json", action="store_true", help="Output JSON.")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="Search saved notes by keyword.")
    p_search.add_argument("query", help="Search keyword.")
    p_search.add_argument("--vault", default=None, help="Override vault Markdown path.")
    p_search.add_argument("--json", action="store_true", help="Output JSON.")
    p_search.set_defaults(func=cmd_search)

    p_rev = sub.add_parser("review", help="Print quick Memory Anchor flashcards for review.")
    p_rev.add_argument("--limit", type=int, default=5, help="Max flashcards (default: 5).")
    p_rev.add_argument("--vault", default=None, help="Override vault Markdown path.")
    p_rev.add_argument("--json", action="store_true", help="Output JSON.")
    p_rev.set_defaults(func=cmd_review)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
