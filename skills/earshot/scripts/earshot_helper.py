#!/usr/bin/env python3
"""
Zero-dependency local preflight, preset reference, and MCP config helper for earshot.

Usage:
  python -B skills/earshot/scripts/earshot_helper.py preflight [--json]
  python -B skills/earshot/scripts/earshot_helper.py sets [--json]
  python -B skills/earshot/scripts/earshot_helper.py mcp-config [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
from pathlib import Path
from typing import List, Optional

SKILL_ROOT = Path(__file__).resolve().parent.parent

READY_SETS = [
    {
        "set": "ui",
        "count": 17,
        "summary": "Tactile hand-action interface sounds (mechanical key tap, hover, toggle, page next/back, drawer open/close, shutter success, knocks)",
        "example_cmd": "earshot make --set ui -o public/sounds --format webm,mp3 --sprite sprite",
    },
    {
        "set": "game",
        "count": 22,
        "summary": "Game menus, pickups, coins, rewards, fanfare jingles, hits, and actions",
        "example_cmd": "earshot make --set game -o public/sounds --format webm,mp3 --sprite sprite",
    },
    {
        "set": "arcade",
        "count": 16,
        "summary": "Authentic 8-bit chiptune console channels (coin/chip, jump/chip, laser/chip)",
        "example_cmd": "earshot make --set arcade -o public/sounds --format webm,mp3 --sprite sprite",
    },
    {
        "set": "film",
        "count": 17,
        "summary": "Motion-design hits, whooshes, ticks, titles, impacts, risers, and glints calibrated to pro launch films",
        "example_cmd": "earshot make --set film -o audio/sfx --format wav",
    },
]


def find_earshot_bin() -> Optional[str]:
    found = shutil.which("earshot")
    if found:
        return found
    cand = Path.home() / ".local" / "bin" / ("earshot.exe" if os.name == "nt" else "earshot")
    if cand.is_file():
        return str(cand)
    return None


def run_first_line(cmd: List[str], timeout: int = 12) -> Optional[str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0] if out else None
    except Exception:
        return None


def cmd_preflight(args: argparse.Namespace) -> int:
    earshot_bin = find_earshot_bin()
    ffmpeg_raw = run_first_line(["ffmpeg", "-version"])
    uv_raw = run_first_line(["uv", "--version"])
    real_sound_skill = SKILL_ROOT / "modules" / "real-sound" / "SKILL.md"
    real_sound_scripts = list((SKILL_ROOT / "modules" / "real-sound" / "scripts").glob("*")) if (SKILL_ROOT / "modules" / "real-sound" / "scripts").is_dir() else []

    doctor_out = None
    if earshot_bin:
        try:
            proc = subprocess.run(
                [earshot_bin, "doctor"],
                capture_output=True,
                text=True,
                timeout=20,
                encoding="utf-8",
                errors="replace",
            )
            doctor_out = (proc.stdout or proc.stderr or "").strip()
        except Exception as exc:
            doctor_out = f"error running doctor: {exc}"

    report = {
        "skill_root": str(SKILL_ROOT),
        "earshot_bin": earshot_bin,
        "earshot_installed": bool(earshot_bin),
        "ffmpeg": {"raw": ffmpeg_raw, "ok": bool(ffmpeg_raw)},
        "uv": {"raw": uv_raw, "ok": bool(uv_raw)},
        "real_sound_module_ready": real_sound_skill.is_file(),
        "real_sound_scripts_count": len(real_sound_scripts),
        "doctor_summary": doctor_out.splitlines()[:8] if doctor_out else [],
        "install_cmd_base_mcp": 'uv tool install --python 3.12 "earshot[mcp] @ git+https://github.com/Leonxlnx/earshot"',
        "install_cmd_listen_mcp": 'uv tool install --python 3.12 --force "earshot[listen,mcp] @ git+https://github.com/Leonxlnx/earshot"',
    }

    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print("Earshot Preflight Check")
        print("-" * 64)
        print(f"earshot CLI      : {'PASS' if earshot_bin else 'NOT INSTALLED'} ({earshot_bin or 'run uv tool install'})")
        print(f"FFmpeg (webm/mp3): {'PASS' if ffmpeg_raw else 'OPTIONAL'} ({(ffmpeg_raw or 'wav/flac only')[:56]})")
        print(f"uv               : {'PASS' if uv_raw else 'OPTIONAL'} ({uv_raw or 'not found'})")
        print(f"real-sound mod   : {'PASS' if real_sound_skill.is_file() else 'MISS'} ({len(real_sound_scripts)} scripts)")
        if doctor_out:
            print("-" * 64)
            for line in doctor_out.splitlines()[:10]:
                print("  " + line)
        elif not earshot_bin:
            print("Install CLI+MCP  : " + report["install_cmd_base_mcp"])

    return 0 if earshot_bin else 1


def cmd_sets(args: argparse.Namespace) -> int:
    if args.json:
        print(json.dumps({"sets": READY_SETS}, indent=2))
    else:
        print("Earshot Ready-Made Sound Sets (MIT + CC0 Public Domain):")
        for s in READY_SETS:
            print(f"  - {s['set']:<8} ({s['count']} sounds): {s['summary']}")
            print(f"    Cmd: {s['example_cmd']}")
    return 0


def cmd_mcp_config(args: argparse.Namespace) -> int:
    earshot_bin = find_earshot_bin() or "earshot"
    cfg = {
        "mcpServers": {
            "earshot": {
                "command": earshot_bin,
                "args": ["mcp"],
                "env": {
                    "EARSHOT_THREADS": "3"
                },
            }
        }
    }
    print(json.dumps(cfg, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency preflight, sound-set reference, and MCP config helper for earshot."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("preflight", help="Check earshot CLI, FFmpeg, uv, real-sound scripts, and earshot doctor.")
    p_pre.add_argument("--json", action="store_true", help="Output JSON.")
    p_pre.set_defaults(func=cmd_preflight)

    p_sets = sub.add_parser("sets", help="Show ready-made ui/game/arcade/film sound sets and export commands.")
    p_sets.add_argument("--json", action="store_true", help="Output JSON.")
    p_sets.set_defaults(func=cmd_sets)

    p_mcp = sub.add_parser("mcp-config", help="Print .mcp.json configuration snippet for the 20-tool earshot MCP server.")
    p_mcp.add_argument("--json", action="store_true", help="Output JSON (default).")
    p_mcp.set_defaults(func=cmd_mcp_config)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
