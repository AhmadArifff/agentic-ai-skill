#!/usr/bin/env python3
"""
remocn_catalog.py - Zero-dependency Python stdlib helper for the Remocn skill.

Commands:
  probe         Check live reachability of remocn.dev/llms-components.txt and /mcp
  search        Search the 900+ Remocn components without loading 380KB into context
  info          Fetch one component's exact .md docs page from the live index
  check-project Verify a Remotion project's components.json, tsconfig.json, and remotion.config
  budget        Compute 30fps-storyboard -> 60fps-composition frame budgets & review still frames
"""

import argparse
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

INDEX_URL = "https://remocn.dev/llms-components.txt"
MCP_URL = "https://remocn.dev/mcp"
USER_AGENT = "remocn-skill-helper/1.0"
CACHE_TTL_SECONDS = 86400  # 24 hours
DOCS_LINK_RE = re.compile(r"\[[^\]]*\]\((https?://[^)\s]+)\)")
FRAMES_RE = re.compile(r"^(\d+)f$", re.IGNORECASE)


def cache_path() -> Path:
    base = Path(tempfile.gettempdir()) / "remocn-skill-cache"
    base.mkdir(parents=True, exist_ok=True)
    return base / "llms-components.txt"


def fetch_url(url: str, timeout: int = 12) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read().decode("utf-8", errors="replace")


def load_index(refresh: bool = False, timeout: int = 12) -> tuple[str, str]:
    cp = cache_path()
    if not refresh and cp.exists():
        age = time.time() - cp.stat().st_mtime
        if age < CACHE_TTL_SECONDS and cp.stat().st_size > 1000:
            return cp.read_text(encoding="utf-8", errors="replace"), f"cache ({int(age)}s old)"
    text = fetch_url(INDEX_URL, timeout=timeout)
    cp.write_text(text, encoding="utf-8")
    return text, "live"


def parse_index(markdown_text: str) -> list[dict]:
    entries = []
    section = "General"
    headers = []
    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            section = line[3:].strip()
            headers = []
            continue
        if not line.startswith("|") or not line.endswith("|"):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells:
            continue
        if all(set(c) <= {"-", ":", " "} for c in cells):
            continue
        if cells[0].lower() == "component":
            headers = [c.lower() for c in cells]
            continue
        if not headers or len(cells) < 5:
            continue
        row = {}
        for idx, h in enumerate(headers):
            row[h] = cells[idx] if idx < len(cells) else ""
        comp = row.get("component", "").strip("` ").strip()
        if not comp:
            continue
        docs_cell = row.get("docs", "")
        m_doc = DOCS_LINK_RE.search(docs_cell)
        docs_url = m_doc.group(1) if m_doc else docs_cell.strip()
        if docs_url and not docs_url.endswith(".md"):
            docs_url = docs_url.rstrip("/") + ".md"
        length_raw = row.get("length", "").strip()
        m_len = FRAMES_RE.match(length_raw)
        length_30 = int(m_len.group(1)) if m_len else None
        entries.append({
            "component": comp,
            "section": section,
            "looks_like": row.get("looks like", ""),
            "use_for": row.get("use for", ""),
            "avoid_for": row.get("avoid for", ""),
            "length": length_raw,
            "length_30fps": length_30,
            "length_60fps": length_30 * 2 if length_30 is not None else None,
            "vibe": row.get("vibe", "").strip(),
            "tier": row.get("tier", "").strip(),
            "deps": row.get("deps", "").strip(),
            "docs_url": docs_url,
            "install_cmd": f"npx shadcn@latest add @remocn/{comp}",
        })
    return entries


def cmd_probe(args: argparse.Namespace) -> int:
    result = {"index_url": INDEX_URL, "mcp_url": MCP_URL}
    try:
        text, source = load_index(refresh=args.refresh, timeout=args.timeout)
        entries = parse_index(text)
        sections = sorted({e["section"] for e in entries})
        tiers = {}
        for e in entries:
            tiers[e["tier"] or "unknown"] = tiers.get(e["tier"] or "unknown", 0) + 1
        result["index_ok"] = True
        result["index_source"] = source
        result["component_count"] = len(entries)
        result["section_count"] = len(sections)
        result["sections"] = sections
        result["tiers"] = tiers
    except Exception as exc:
        result["index_ok"] = False
        result["index_error"] = str(exc)

    # Probe MCP endpoint lightly (POST JSON-RPC initialize or GET status)
    mcp_payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "remocn-catalog-probe", "version": "1.0"},
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        MCP_URL,
        data=mcp_payload,
        method="POST",
        headers={
            "User-Agent": USER_AGENT,
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as resp:
            result["mcp_ok"] = resp.status < 400
            result["mcp_status"] = resp.status
    except urllib.error.HTTPError as exc:
        # 400/405/406 still confirms host is alive and serving the MCP route
        result["mcp_ok"] = exc.code in (200, 202, 400, 405, 406)
        result["mcp_status"] = exc.code
    except Exception as exc:
        result["mcp_ok"] = False
        result["mcp_error"] = str(exc)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Index : {'OK' if result.get('index_ok') else 'FAIL'} ({result.get('component_count', 0)} components across {result.get('section_count', 0)} sections, source={result.get('index_source', 'n/a')})")
        print(f"MCP   : {'OK' if result.get('mcp_ok') else 'FAIL'} (HTTP {result.get('mcp_status', 'n/a')}) -> {MCP_URL}")
        if result.get("tiers"):
            print(f"Tiers : {result['tiers']}")
    return 0 if result.get("index_ok") else 1


def cmd_search(args: argparse.Namespace) -> int:
    text, source = load_index(refresh=args.refresh, timeout=args.timeout)
    entries = parse_index(text)
    tokens = [t.lower() for t in re.split(r"[\s,]+", args.query.strip()) if t] if args.query else []
    scored = []
    for e in entries:
        if args.section and args.section.lower() not in e["section"].lower():
            continue
        if args.vibe and args.vibe.lower() != e["vibe"].lower():
            continue
        if args.tier and args.tier.lower() != e["tier"].lower():
            continue
        score = 0
        if not tokens:
            score = 1
        else:
            name_l = e["component"].lower()
            sec_l = e["section"].lower()
            looks_l = e["looks_like"].lower()
            use_l = e["use_for"].lower()
            for tok in tokens:
                if tok == name_l:
                    score += 12
                elif tok in name_l:
                    score += 6
                if tok in sec_l:
                    score += 3
                if tok in looks_l:
                    score += 4
                if tok in use_l:
                    score += 3
        if score > 0:
            scored.append((score, e))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["component"]))
    top = [item for _, item in scored[: args.limit]]

    if args.json:
        print(json.dumps({
            "query": args.query,
            "source": source,
            "total_catalog": len(entries),
            "matched": len(scored),
            "results": top,
        }, indent=2))
    else:
        print(f"Matched {len(scored)} of {len(entries)} components (showing top {len(top)}, source={source}):")
        for r in top:
            len_txt = f"{r['length']} (60fps: {r['length_60fps']}f)" if r["length_60fps"] else r["length"]
            print(f"- {r['component']} [{r['section']} | {r['tier']} | vibe={r['vibe']} | {len_txt}]")
            if r["looks_like"]:
                print(f"    Looks like: {r['looks_like'][:120]}")
            print(f"    Install   : {r['install_cmd']}")
            print(f"    Docs      : {r['docs_url']}")
    return 0


def cmd_info(args: argparse.Namespace) -> int:
    text, _ = load_index(refresh=args.refresh, timeout=args.timeout)
    entries = parse_index(text)
    target = args.name.strip().lstrip("@remocn/").lower()
    if target.startswith("remocn/"):
        target = target.split("/", 1)[1]
    match = next((e for e in entries if e["component"].lower() == target), None)
    if not match:
        suggestions = [e["component"] for e in entries if target in e["component"].lower()][:8]
        err = {"error": f"Component '{args.name}' not found in live Remocn index", "suggestions": suggestions}
        print(json.dumps(err, indent=2) if args.json else f"ERROR: {err['error']}\nSuggestions: {', '.join(suggestions)}")
        return 1
    doc_md = fetch_url(match["docs_url"], timeout=args.timeout)
    if args.json:
        print(json.dumps({"meta": match, "markdown": doc_md}, indent=2))
    else:
        print(f"# {match['component']} ({match['section']} | {match['tier']} | vibe={match['vibe']} | length={match['length']})")
        print(f"Install: {match['install_cmd']}")
        print(f"Docs   : {match['docs_url']}\n")
        print(doc_md[: args.max_chars])
        if len(doc_md) > args.max_chars:
            print(f"\n... [truncated at {args.max_chars} chars; pass --max-chars {len(doc_md)} for full page]")
    return 0


def cmd_check_project(args: argparse.Namespace) -> int:
    root = Path(args.project).resolve()
    checks = []
    ready = True

    def add(name: str, ok: bool, detail: str):
        nonlocal ready
        if not ok:
            ready = False
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "detail": detail})

    pkg_path = root / "package.json"
    if not pkg_path.exists():
        add("package.json", False, f"Not found in {root}; create a Remotion project with `npx create-video@latest --yes --blank <folder>`")
    else:
        try:
            pkg = json.loads(pkg_path.read_text(encoding="utf-8-sig"))
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            has_remotion = "remotion" in deps
            add("remotion_dependency", has_remotion, f"remotion={deps.get('remotion')}" if has_remotion else "No `remotion` dependency in package.json")
        except Exception as exc:
            add("package.json", False, f"Invalid JSON: {exc}")

    comp_path = root / "components.json"
    if not comp_path.exists():
        add("components.json", False, "Missing components.json (run workflows/setup/SKILL.md step 1)")
    else:
        try:
            cj = json.loads(comp_path.read_text(encoding="utf-8-sig"))
            reg = cj.get("registries", {}).get("@remocn")
            add("remocn_registry", bool(reg), f"@remocn -> {reg}" if reg else "Missing registries['@remocn'] in components.json")
        except Exception as exc:
            add("components.json", False, f"Invalid JSON: {exc}")

    tsconfig_path = root / "tsconfig.json"
    if not tsconfig_path.exists():
        add("tsconfig_alias", False, "Missing tsconfig.json")
    else:
        raw_ts = tsconfig_path.read_text(encoding="utf-8-sig", errors="replace")
        has_at = bool(re.search(r'"@/\*"\s*:', raw_ts))
        add("tsconfig_alias", has_at, "`@/*` path alias found in tsconfig.json" if has_at else "Missing `\"@/*\": [\"./src/*\"]` in tsconfig.json (workflows/setup/SKILL.md step 2)")

    rc_ts = root / "remotion.config.ts"
    rc_js = root / "remotion.config.js"
    rc_file = rc_ts if rc_ts.exists() else (rc_js if rc_js.exists() else None)
    if not rc_file:
        add("remotion_config_alias", False, "Missing remotion.config.ts / remotion.config.js (workflows/setup/SKILL.md step 3)")
    else:
        raw_rc = rc_file.read_text(encoding="utf-8-sig", errors="replace")
        has_alias = "withRemocnAlias" in raw_rc or ("overrideWebpackConfig" in raw_rc and '"@"' in raw_rc)
        add("remotion_config_alias", has_alias, f"Alias configured in {rc_file.name}" if has_alias else f"Missing withRemocnAlias in {rc_file.name} (workflows/setup/SKILL.md step 3)")

    payload = {"project": str(root), "ready": ready, "checks": checks}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Remocn Project Readiness: {'READY' if ready else 'NEEDS SETUP'} ({root})")
        for c in checks:
            print(f"  [{c['status']}] {c['check']}: {c['detail']}")
    return 0 if ready else 1


def cmd_budget(args: argparse.Namespace) -> int:
    fps = args.fps
    scale = fps / 30.0
    beat_specs = [b.strip() for b in args.beats.split(",") if b.strip()]
    trans_specs = [int(t.strip()) for t in args.transitions.split(",") if t.strip()] if args.transitions else []

    if len(trans_specs) < max(0, len(beat_specs) - 1):
        trans_specs.extend([0] * (len(beat_specs) - 1 - len(trans_specs)))

    beats = []
    start_30 = 0
    total_seq_30 = 0
    total_trans_30 = sum(trans_specs[: max(0, len(beat_specs) - 1)])

    for idx, spec in enumerate(beat_specs):
        parts = spec.split("+")
        own_30 = int(parts[0])
        hold_30 = int(parts[1]) if len(parts) > 1 else 30
        seq_30 = own_30 + hold_30
        total_seq_30 += seq_30
        trans_out_30 = trans_specs[idx] if idx < len(beat_specs) - 1 else 0

        entry_30 = start_30 + 2
        settled_30 = start_30 + own_30
        end_hold_30 = max(start_30, start_30 + seq_30 - 2)

        beats.append({
            "beat": idx + 1,
            "own_30fps": own_30,
            "hold_30fps": hold_30,
            "sequence_30fps": seq_30,
            "durationInFrames_comp": round(seq_30 * scale),
            "transition_out_30fps": trans_out_30,
            "transition_out_comp": round(trans_out_30 * scale),
            "start_30fps": start_30,
            "start_comp": round(start_30 * scale),
            "review_frames_comp": {
                "entry": round(entry_30 * scale),
                "settled": round(settled_30 * scale),
                "end_of_hold": round(end_hold_30 * scale),
            },
        })
        start_30 = start_30 + seq_30 - trans_out_30

    planned_30 = total_seq_30 - total_trans_30
    planned_comp = round(planned_30 * scale)
    planned_sec = round(planned_30 / 30.0, 2)

    # Clamp review frames cleanly within [0, planned_comp - 1]
    max_frame = max(0, planned_comp - 1)
    for b in beats:
        for k, v in b["review_frames_comp"].items():
            b["review_frames_comp"][k] = min(max_frame, max(0, v))

    target_status = None
    if args.target_sec:
        diff_pct = ((planned_sec - args.target_sec) / args.target_sec) * 100.0
        target_status = {
            "target_sec": args.target_sec,
            "diff_pct": round(diff_pct, 1),
            "within_10pct": abs(diff_pct) <= 10.0,
        }

    out = {
        "fps": fps,
        "scale_from_30fps": scale,
        "planned_30fps": planned_30,
        "meta_durationInFrames": planned_comp,
        "planned_seconds": planned_sec,
        "target_check": target_status,
        "beats": beats,
    }
    if args.json:
        print(json.dumps(out, indent=2))
    else:
        print(f"Planned: {planned_30}f @30fps -> meta.durationInFrames={planned_comp} @{fps}fps ({planned_sec}s)")
        if target_status:
            flag = "OK" if target_status["within_10pct"] else "OUT OF +/-10% BUDGET"
            print(f"Target : {target_status['target_sec']}s (delta {target_status['diff_pct']:+.1f}% -> {flag})")
        for b in beats:
            rf = b["review_frames_comp"]
            print(
                f"  Beat {b['beat']}: seq={b['sequence_30fps']}f@30 -> durationInFrames={b['durationInFrames_comp']}@{fps} "
                f"| trans={b['transition_out_comp']}f | stills=[entry:{rf['entry']}, settled:{rf['settled']}, end:{rf['end_of_hold']}]"
            )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency Remocn catalog & storyboard budget CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_probe = sub.add_parser("probe", help="Check live remocn.dev index and MCP endpoint")
    p_probe.add_argument("--timeout", type=int, default=12)
    p_probe.add_argument("--refresh", action="store_true")
    p_probe.add_argument("--json", action="store_true")

    p_search = sub.add_parser("search", help="Search the live Remocn component catalog")
    p_search.add_argument("query", nargs="?", default="", help="Keywords to match across name/looks/use/section")
    p_search.add_argument("--section", default="", help="Filter by section name (e.g. Typography, Ai, Transitions)")
    p_search.add_argument("--vibe", default="", help="Filter by vibe (tech|premium|data|clean|playful|social|paper)")
    p_search.add_argument("--tier", default="", help="Filter by tier (remocn|remocn-ui)")
    p_search.add_argument("--limit", type=int, default=10)
    p_search.add_argument("--timeout", type=int, default=12)
    p_search.add_argument("--refresh", action="store_true")
    p_search.add_argument("--json", action="store_true")

    p_info = sub.add_parser("info", help="Fetch full Markdown docs for one component")
    p_info.add_argument("name", help="Component slug (e.g. blur-out-up, whip-pan, agent-run)")
    p_info.add_argument("--max-chars", type=int, default=6000)
    p_info.add_argument("--timeout", type=int, default=12)
    p_info.add_argument("--refresh", action="store_true")
    p_info.add_argument("--json", action="store_true")

    p_check = sub.add_parser("check-project", help="Check Remotion project setup for @remocn shadcn installs")
    p_check.add_argument("project", nargs="?", default=".", help="Remotion project root directory")
    p_check.add_argument("--json", action="store_true")

    p_budget = sub.add_parser("budget", help="Calculate 30fps-to-60fps frame budgets and scene-reviewer still frames")
    p_budget.add_argument("--beats", required=True, help="Comma-separated own+hold @30fps, e.g. '45+120,150+60,60+60'")
    p_budget.add_argument("--transitions", default="", help="Comma-separated transition lengths @30fps, e.g. '18,15'")
    p_budget.add_argument("--fps", type=int, default=60, help="Composition frame rate (default 60)")
    p_budget.add_argument("--target-sec", type=float, default=None, help="Optional target duration in seconds (+/-10%% check)")
    p_budget.add_argument("--json", action="store_true")

    args = parser.parse_args()
    handlers = {
        "probe": cmd_probe,
        "search": cmd_search,
        "info": cmd_info,
        "check-project": cmd_check_project,
        "budget": cmd_budget,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
