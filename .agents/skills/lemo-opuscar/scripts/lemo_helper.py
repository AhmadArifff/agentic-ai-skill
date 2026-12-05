#!/usr/bin/env python3
"""
Zero-dependency local preflight and 99-style catalog helper for Lemo-Opuscar.

Reads the user's local sparse library (default: ~/lemo-opuscar) and custom styles
folder (~/lemo-my-styles) without duplicating CC BY-NC upstream style docs into
the Agentic AI Hub repository.

Usage:
  python -B skills/lemo-opuscar/scripts/lemo_helper.py preflight [--json]
  python -B skills/lemo-opuscar/scripts/lemo_helper.py list [--category <text>] [--image-gen-only] [--limit 30] [--json]
  python -B skills/lemo-opuscar/scripts/lemo_helper.py search <query> [--json]
  python -B skills/lemo-opuscar/scripts/lemo_helper.py info <slug> [--json]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import List, Optional

IMAGE_GEN_SLUGS = {"manga-panels", "text-flash-cuts", "comic-history"}


@dataclass
class StyleEntry:
    slug: str
    name_en: str
    name_zh: str
    category: str
    demo_title: str
    formerly: str
    needs_image_gen: bool
    source: str  # "library" | "custom"
    style_md_path: str


def default_lib_path() -> Path:
    env_home = os.environ.get("LEMO_OPUSCAR_HOME")
    if env_home:
        return Path(env_home).expanduser()
    return Path.home() / "lemo-opuscar"


def default_custom_dir() -> Path:
    return Path.home() / "lemo-my-styles"


def run_version_cmd(cmd: List[str]) -> Optional[str]:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=6,
            encoding="utf-8",
            errors="replace",
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0] if out else None
    except Exception:
        return None


def find_git_bash() -> Optional[str]:
    candidates = [
        r"C:\Program Files\Git\bin\sh.exe",
        r"C:\Program Files\Git\usr\bin\sh.exe",
    ]
    for c in candidates:
        if os.path.isfile(c):
            return c
    if os.name != "nt":
        return shutil.which("sh")
    return None


def parse_version_major(text: Optional[str], pattern: str) -> Optional[int]:
    if not text:
        return None
    m = re.search(pattern, text)
    return int(m.group(1)) if m else None


def parse_styles_index(lib_dir: Path) -> List[StyleEntry]:
    index_md = lib_dir / "styles" / "README.md"
    entries: List[StyleEntry] = []
    if not index_md.is_file():
        return entries

    current_category = "Uncategorized"
    for raw_line in index_md.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if line.startswith("## "):
            current_category = line[3:].strip()
            continue
        if not line.startswith("|") or line.startswith("|---") or "| Style |" in line:
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) < 3:
            continue
        name_en = cols[0]
        name_zh = cols[1]
        folder_col = cols[2]
        demo_title = cols[3].strip("* ") if len(cols) > 3 else ""
        formerly = cols[4] if len(cols) > 4 else ""

        m_slug = re.search(r"`([^`]+)`", folder_col)
        if not m_slug:
            continue
        slug = m_slug.group(1).strip()
        needs_img = ("✦" in name_en) or ("✦" in name_zh) or (slug in IMAGE_GEN_SLUGS)
        clean_en = name_en.replace("✦", "").strip()
        clean_zh = name_zh.replace("✦", "").strip()
        style_md = lib_dir / "styles" / slug / "STYLE.md"

        entries.append(
            StyleEntry(
                slug=slug,
                name_en=clean_en,
                name_zh=clean_zh,
                category=current_category,
                demo_title=demo_title,
                formerly=formerly,
                needs_image_gen=needs_img,
                source="library",
                style_md_path=str(style_md),
            )
        )
    return entries


def load_custom_styles(custom_dir: Path) -> List[StyleEntry]:
    entries: List[StyleEntry] = []
    if not custom_dir.is_dir():
        return entries
    for child in sorted(custom_dir.iterdir()):
        if not child.is_dir():
            continue
        style_md = child / "STYLE.md"
        if style_md.is_file():
            entries.append(
                StyleEntry(
                    slug=child.name,
                    name_en=child.name,
                    name_zh="",
                    category="My Styles (~/lemo-my-styles)",
                    demo_title="Custom Style",
                    formerly="",
                    needs_image_gen=False,
                    source="custom",
                    style_md_path=str(style_md),
                )
            )
    return entries


def cmd_preflight(args: argparse.Namespace) -> int:
    lib_dir = Path(args.lib).expanduser() if args.lib else default_lib_path()
    custom_dir = default_custom_dir()

    node_ver = run_version_cmd(["node", "-v"])
    node_major = parse_version_major(node_ver, r"v(\d+)\.")
    ffmpeg_ver = run_version_cmd(["ffmpeg", "-version"])
    ffmpeg_major = parse_version_major(ffmpeg_ver, r"ffmpeg version n?(\d+)\.")
    python_ver = run_version_cmd([sys.executable, "--version"])
    uv_ver = run_version_cmd(["uv", "--version"])
    git_bash = find_git_bash()

    lib_ready = (lib_dir / "AGENTS.md").is_file() and (lib_dir / "core" / "render").is_dir()
    style_mds = list((lib_dir / "styles").glob("*/STYLE.md")) if (lib_dir / "styles").is_dir() else []
    custom_styles = load_custom_styles(custom_dir)

    core_deps = (lib_dir / "node_modules" / ".lemo-ok").is_file() and (lib_dir / ".venv" / ".lemo-core").is_file()
    voice_deps = (
        (lib_dir / ".venv" / ".lemo-voice").is_file()
        and (lib_dir / "core" / "tts" / "kokoro-v1.0.onnx").is_file()
    )
    music_deps = (lib_dir / ".venv" / ".lemo-music").is_file()

    report = {
        "system_tools": {
            "node": {"raw": node_ver, "ok": bool(node_major and node_major >= 20), "required": ">=20"},
            "ffmpeg": {"raw": ffmpeg_ver, "ok": bool(ffmpeg_major and ffmpeg_major >= 7), "required": ">=7"},
            "python": {"raw": python_ver, "ok": sys.version_info >= (3, 11), "required": ">=3.11"},
            "uv": {"raw": uv_ver, "ok": bool(uv_ver), "note": "Recommended for Python 3.12 Kokoro TTS venv"},
            "git_bash": {"path": git_bash, "ok": bool(git_bash)},
        },
        "library": {
            "path": str(lib_dir),
            "installed": lib_ready,
            "styles_count": len(style_mds),
            "packages": {"core": core_deps, "voice": voice_deps, "music": music_deps},
        },
        "custom_styles": {
            "path": str(custom_dir),
            "count": len(custom_styles),
            "slugs": [c.slug for c in custom_styles],
        },
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print("Lemo-Opuscar Preflight Check")
        print("-" * 64)
        print(f"Node (>=20)      : {'PASS' if report['system_tools']['node']['ok'] else 'MISS'} ({node_ver or 'not found'})")
        print(f"FFmpeg (>=7)     : {'PASS' if report['system_tools']['ffmpeg']['ok'] else 'MISS'} ({(ffmpeg_ver or 'not found')[:60]})")
        print(f"Python (>=3.11)  : {'PASS' if report['system_tools']['python']['ok'] else 'MISS'} ({python_ver or 'not found'})")
        print(f"uv               : {'PASS' if report['system_tools']['uv']['ok'] else 'OPTIONAL'} ({uv_ver or 'not found'})")
        print(f"Git Bash (sh)    : {'PASS' if git_bash else 'MISS'} ({git_bash or 'not found'})")
        print("-" * 64)
        print(f"Library Path     : {lib_dir} ({'READY' if lib_ready else 'NOT CLONED'})")
        print(f"STYLE.md Count   : {len(style_mds)}")
        print(
            f"Installed Tiers  : core={'OK' if core_deps else 'NO'} | "
            f"voice={'OK' if voice_deps else 'NO'} | music={'OK' if music_deps else 'NO'}"
        )
        print(f"Custom Styles    : {len(custom_styles)} in {custom_dir}")
        if not core_deps and git_bash:
            print(f'Next Step (deps) : & "{git_bash}" "skills/lemo-opuscar/scripts/setup.sh" deps')

    ok = (
        report["system_tools"]["node"]["ok"]
        and report["system_tools"]["ffmpeg"]["ok"]
        and report["system_tools"]["python"]["ok"]
        and lib_ready
    )
    return 0 if ok else 1


def load_all_styles(lib_dir: Path) -> List[StyleEntry]:
    return load_custom_styles(default_custom_dir()) + parse_styles_index(lib_dir)


def cmd_list(args: argparse.Namespace) -> int:
    lib_dir = Path(args.lib).expanduser() if args.lib else default_lib_path()
    styles = load_all_styles(lib_dir)
    if args.category:
        q = args.category.lower()
        styles = [s for s in styles if q in s.category.lower()]
    if args.image_gen_only:
        styles = [s for s in styles if s.needs_image_gen]
    total = len(styles)
    shown = styles[: args.limit] if args.limit > 0 else styles

    if args.json:
        print(json.dumps({"total": total, "shown": len(shown), "styles": [asdict(s) for s in shown]}, indent=2, ensure_ascii=False))
    else:
        print(f"Lemo-Opuscar Styles ({len(shown)}/{total} shown from {lib_dir})")
        for s in shown:
            flag = " [IMG-GEN]" if s.needs_image_gen else ""
            zh = f" ({s.name_zh})" if s.name_zh else ""
            print(f"  - {s.slug:<26} | {s.name_en}{zh}{flag} | {s.category}")
    return 0


def cmd_search(args: argparse.Namespace) -> int:
    lib_dir = Path(args.lib).expanduser() if args.lib else default_lib_path()
    styles = load_all_styles(lib_dir)
    q = args.query.lower()
    hits = [
        s
        for s in styles
        if q in s.slug.lower()
        or q in s.name_en.lower()
        or q in s.name_zh.lower()
        or q in s.category.lower()
        or q in s.demo_title.lower()
        or q in s.formerly.lower()
    ]
    if args.json:
        print(json.dumps({"query": args.query, "count": len(hits), "matches": [asdict(s) for s in hits]}, indent=2, ensure_ascii=False))
    else:
        print(f"Search '{args.query}': {len(hits)} match(es)")
        for s in hits:
            flag = " [IMG-GEN]" if s.needs_image_gen else ""
            zh = f" ({s.name_zh})" if s.name_zh else ""
            print(f"  - {s.slug:<26} | {s.name_en}{zh}{flag} | {s.category}")
            print(f"    STYLE.md: {s.style_md_path}")
    return 0 if hits else 1


def cmd_info(args: argparse.Namespace) -> int:
    lib_dir = Path(args.lib).expanduser() if args.lib else default_lib_path()
    styles = load_all_styles(lib_dir)
    target = next((s for s in styles if s.slug.lower() == args.slug.lower()), None)
    if not target:
        print(f"Style slug not found: {args.slug}", file=sys.stderr)
        return 1

    style_path = Path(target.style_md_path)
    demo_dir = style_path.parent / "demo"
    git_bash = find_git_bash() or "sh"
    payload = {
        **asdict(target),
        "style_md_exists": style_path.is_file(),
        "demo_fetched": demo_dir.is_dir() and any(demo_dir.iterdir()),
        "fetch_demo_cmd": f'& "{git_bash}" "skills/lemo-opuscar/scripts/setup.sh" demo {target.slug}',
        "gallery_url": f"https://lemomo-ai.github.io/lemo-opuscar/styles/{target.slug}/",
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"Style Slug      : {target.slug}")
        print(f"Name            : {target.name_en}" + (f" ({target.name_zh})" if target.name_zh else ""))
        print(f"Category        : {target.category}")
        print(f"Demo Film       : {target.demo_title or '(none)'}")
        print(f"Needs Image Gen : {'YES (external image tool required)' if target.needs_image_gen else 'NO (100% code-rendered)'}")
        print(f"STYLE.md        : {target.style_md_path} ({'EXISTS' if payload['style_md_exists'] else 'MISSING'})")
        print(f"Demo Source     : {'FETCHED' if payload['demo_fetched'] else 'NOT FETCHED YET'}")
        print(f"Gallery URL     : {payload['gallery_url']}")
        if not payload["demo_fetched"] and target.source == "library":
            print(f"Fetch Demo Cmd  : {payload['fetch_demo_cmd']}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Zero-dependency preflight and 99-style search helper for Lemo-Opuscar."
    )
    parser.add_argument("--lib", default=None, help="Override Lemo-Opuscar library path (default: ~/lemo-opuscar).")
    sub = parser.add_subparsers(dest="command", required=True)

    p_pre = sub.add_parser("preflight", help="Verify system prerequisites, ~/lemo-opuscar library, and installed package tiers.")
    p_pre.add_argument("--json", action="store_true", help="Output JSON.")
    p_pre.set_defaults(func=cmd_preflight)

    p_list = sub.add_parser("list", help="List available styles from ~/lemo-opuscar/styles/README.md and ~/lemo-my-styles.")
    p_list.add_argument("--category", default=None, help="Filter by category substring (e.g. 3D, Painting, Documentary).")
    p_list.add_argument("--image-gen-only", action="store_true", help="Show only styles requiring an external image generator.")
    p_list.add_argument("--limit", type=int, default=30, help="Max styles to display (0 = all; default: 30).")
    p_list.add_argument("--json", action="store_true", help="Output JSON.")
    p_list.set_defaults(func=cmd_list)

    p_search = sub.add_parser("search", help="Search all 99 styles + custom styles by English, Chinese, slug, or category.")
    p_search.add_argument("query", help="Search keyword.")
    p_search.add_argument("--json", action="store_true", help="Output JSON.")
    p_search.set_defaults(func=cmd_search)

    p_info = sub.add_parser("info", help="Show exact STYLE.md path, image-gen requirement, and demo fetch command for a slug.")
    p_info.add_argument("slug", help="Style folder slug (e.g. neon-tubes, watercolor, lidar-survey).")
    p_info.add_argument("--json", action="store_true", help="Output JSON.")
    p_info.set_defaults(func=cmd_info)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
