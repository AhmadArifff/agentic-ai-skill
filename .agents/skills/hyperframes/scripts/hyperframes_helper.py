#!/usr/bin/env python3
"""
Zero-dependency local preflight, module directory, and bundled SFX catalog CLI
for the upgraded HyperFrames skill suite (v0.10.15+, Apache-2.0).

Usage:
  python -B skills/hyperframes/scripts/hyperframes_helper.py preflight [--json]
  python -B skills/hyperframes/scripts/hyperframes_helper.py modules [--tier core|ondemand|compat|all] [--json]
  python -B skills/hyperframes/scripts/hyperframes_helper.py sfx [--query <text>] [--json]
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent

MODULE_SPECS = [
    ("hyperframes", "core", "SKILL.md", "Primary HTML-to-MP4 render contract, work loop, captions, overlays, & frame.md"),
    ("hyperframes-cli", "core", "modules/hyperframes-cli/SKILL.md", "CLI workflows: init, check, preview, render, capture, share, cloud/Lambda"),
    ("hyperframes-registry", "core", "modules/hyperframes-registry/SKILL.md", "~450 editable blocks & components (transitions, overlays, charts, maps, 3D)"),
    ("media-use", "core", "modules/media-use/SKILL.md", "Music, 19 bundled SFX, voiceover, cutouts, color grading, & local/HeyGen media"),
    ("reverse-any-video", "core", "modules/reverse-any-video/SKILL.md", "Rebuild any video as an editable frame-accurate HyperFrames HTML project"),
    ("style-sampling", "core", "modules/style-sampling/SKILL.md", "5 proven explainer series styles (Collage, Finance, Science, 3D Brand, 3D Crime)"),
    ("figma", "ondemand", "modules/figma/SKILL.md", "Bring Figma tokens, components, & storyboard frames into motion"),
    ("slideshow", "ondemand", "modules/slideshow/SKILL.md", "Interactive HTML pitch decks with speaker notes & presenter mode"),
    ("remotion-to-hyperframes", "ondemand", "modules/remotion-to-hyperframes/SKILL.md", "Port Remotion/Motion Canvas/Lottie/Three.js code to Apache-2.0 HyperFrames"),
    ("video-beats", "compat", "modules/video-beats/SKILL.md", "Preserved talking-head beat timing overlay module paired with herk-edit-kit"),
]


def run_cmd_first_line(cmd: List[str]) -> Optional[str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=8,
            encoding="utf-8",
            errors="replace",
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0] if out else None
    except Exception:
        return None


def parse_semver(text: Optional[str]) -> Optional[tuple[int, int, int]]:
    if not text:
        return None
    m = re.search(r"v?(\d+)\.(\d+)\.(\d+)", text)
    if not m:
        return None
    return (int(m.group(1)), int(m.group(2)), int(m.group(3)))


def list_sfx_files() -> List[dict]:
    sfx_dir = SKILL_ROOT / "modules" / "media-use" / "audio" / "assets" / "sfx"
    if not sfx_dir.is_dir():
        return []
    out = []
    for f in sorted(sfx_dir.glob("*.mp3")):
        out.append(
            {
                "name": f.stem,
                "filename": f.name,
                "size_kb": round(f.stat().st_size / 1024, 1),
                "path": str(f),
            }
        )
    return out


def cmd_preflight(args: argparse.Namespace) -> int:
    node_raw = run_cmd_first_line(["node", "-v"])
    node_ver = parse_semver(node_raw)
    node_ok = bool(node_ver and (node_ver[0] > 22 or (node_ver[0] == 22 and node_ver[1] >= 19)))

    ffmpeg_raw = run_cmd_first_line(["ffmpeg", "-version"])
    ffmpeg_ok = bool(ffmpeg_raw)

    plugin_cli = SKILL_ROOT / "scripts" / "plugin-cli.mjs"
    modules_status = []
    missing_modules = []
    for name, tier, rel, _ in MODULE_SPECS:
        exists = (SKILL_ROOT / rel).is_file()
        modules_status.append({"name": name, "tier": tier, "path": rel, "exists": exists})
        if not exists:
            missing_modules.append(name)

    sfx_files = list_sfx_files()
    report = {
        "skill_root": str(SKILL_ROOT),
        "node": {"raw": node_raw, "ok": node_ok, "required": ">=22.19"},
        "ffmpeg": {"raw": ffmpeg_raw, "ok": ffmpeg_ok},
        "plugin_cli_exists": plugin_cli.is_file(),
        "modules_total": len(MODULE_SPECS),
        "modules_missing": missing_modules,
        "bundled_sfx_count": len(sfx_files),
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("HyperFrames v0.10.15+ Preflight Check")
        print("-" * 64)
        print(f"Node (>=22.19)  : {'PASS' if node_ok else 'MISS'} ({node_raw or 'not found'})")
        print(f"FFmpeg          : {'PASS' if ffmpeg_ok else 'MISS'} ({(ffmpeg_raw or 'not found')[:60]})")
        print(f"plugin-cli.mjs  : {'PASS' if plugin_cli.is_file() else 'MISS'}")
        print(f"Modules Ready   : {len(MODULE_SPECS) - len(missing_modules)}/{len(MODULE_SPECS)}")
        print(f"Bundled SFX mp3 : {len(sfx_files)}")
        if missing_modules:
            print("Missing Modules : " + ", ".join(missing_modules))
    return 0 if (node_ok and ffmpeg_ok and not missing_modules) else 1


def cmd_modules(args: argparse.Namespace) -> int:
    rows = []
    for name, tier, rel, desc in MODULE_SPECS:
        if args.tier != "all" and tier != args.tier:
            continue
        rows.append(
            {
                "name": name,
                "tier": tier,
                "path": str(SKILL_ROOT / rel),
                "exists": (SKILL_ROOT / rel).is_file(),
                "summary": desc,
            }
        )
    if args.json:
        print(json.dumps({"count": len(rows), "modules": rows}, indent=2))
    else:
        print(f"HyperFrames Modules ({len(rows)}):")
        for r in rows:
            mark = "OK" if r["exists"] else "MISS"
            print(f"  [{r['tier']:<8}] {r['name']:<24} ({mark}) | {r['summary']}")
    return 0


def cmd_sfx(args: argparse.Namespace) -> int:
    items = list_sfx_files()
    if args.query:
        q = args.query.lower()
        items = [i for i in items if q in i["name"].lower() or q in i["filename"].lower()]
    if args.json:
        print(json.dumps({"count": len(items), "sfx": items}, indent=2))
    else:
        print(f"Bundled HyperFrames SFX ({len(items)}):")
        for i in items:
            print(f"  - {i['filename']:<26} ({i['size_kb']:>5.1f} KB) | {i['path']}")
    return 0 if items else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency preflight, module router, and bundled SFX helper for HyperFrames."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("preflight", help="Check Node >=22.19, FFmpeg, modules, and bundled SFX assets.")
    p_pre.add_argument("--json", action="store_true", help="Output JSON.")
    p_pre.set_defaults(func=cmd_preflight)

    p_mod = sub.add_parser("modules", help="List all HyperFrames core, on-demand, and compatibility modules.")
    p_mod.add_argument("--tier", choices=["all", "core", "ondemand", "compat"], default="all", help="Filter by tier.")
    p_mod.add_argument("--json", action="store_true", help="Output JSON.")
    p_mod.set_defaults(func=cmd_modules)

    p_sfx = sub.add_parser("sfx", help="List or search the 19 bundled Apache-2.0 SFX .mp3 assets.")
    p_sfx.add_argument("--query", default=None, help="Filter SFX by filename substring.")
    p_sfx.add_argument("--json", action="store_true", help="Output JSON.")
    p_sfx.set_defaults(func=cmd_sfx)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
