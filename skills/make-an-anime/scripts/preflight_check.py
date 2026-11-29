#!/usr/bin/env python3
"""
preflight_check.py - Zero-dependency cross-platform preflight checker for make-an-anime.

Checks local runtime prerequisites (Ruby 3.2+, Bundler, FFmpeg, FFprobe, ImageMagick,
Node.js 22.12+, Chrome/Edge, Python 3 + optional numpy/Pillow, optional macOS Swift)
and verifies whether FAL_AI_API_KEY is present in the environment (boolean ONLY;
NEVER prints or logs the secret value).

Usage:
  python -B preflight_check.py
  python -B preflight_check.py --json
  python -B preflight_check.py --project /path/to/anime-project --json
"""

import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path


def run_version(cmd: list[str]) -> str | None:
    try:
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=6,
            check=False,
        )
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0].strip() if out else None
    except Exception:
        return None


def parse_semver(text: str | None) -> tuple[int, int] | None:
    if not text:
        return None
    m = re.search(r"(\d+)\.(\d+)", text)
    return (int(m.group(1)), int(m.group(2))) if m else None


def find_browser() -> str | None:
    candidates = [
        "chrome",
        "google-chrome",
        "chromium",
        "msedge",
    ]
    for name in candidates:
        p = shutil.which(name)
        if p:
            return p
    if platform.system() == "Windows":
        win_paths = [
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Microsoft/Edge/Application/msedge.exe",
        ]
        for wp in win_paths:
            if wp.exists():
                return str(wp)
    elif platform.system() == "Darwin":
        mac_chrome = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if mac_chrome.exists():
            return str(mac_chrome)
    return None


def check_tool(name: str, required: bool, binaries: list[str], ver_args: list[str], min_ver: tuple[int, int] | None = None, install_hint: str = "") -> dict:
    found = None
    for b in binaries:
        found = shutil.which(b)
        if found:
            break
    if not found:
        return {
            "name": name,
            "required": required,
            "status": "missing",
            "path": None,
            "detail": install_hint or f"{name} not found on PATH",
        }
    ver_line = run_version([found] + ver_args)
    parsed = parse_semver(ver_line)
    if min_ver and parsed and parsed < min_ver:
        return {
            "name": name,
            "required": required,
            "status": "outdated",
            "path": found,
            "detail": f"{ver_line} (requires >= {min_ver[0]}.{min_ver[1]}). {install_hint}".strip(),
        }
    return {
        "name": name,
        "required": required,
        "status": "ok",
        "path": found,
        "detail": (ver_line or found)[:90],
    }


def check_py_module(mod_name: str) -> bool:
    try:
        __import__(mod_name)
        return True
    except Exception:
        return False


def inspect_project(project_dir: Path) -> dict:
    root = project_dir.resolve()
    expected = {
        "docs/PLAN.md": (root / "docs" / "PLAN.md").exists(),
        "config/style.md": (root / "config" / "style.md").exists(),
        "config/cast.yml": (root / "config" / "cast.yml").exists(),
        "prompts/": (root / "prompts").is_dir(),
        "output/": (root / "output").is_dir(),
        "Rakefile": (root / "Rakefile").exists(),
    }
    return {
        "path": str(root),
        "exists": root.exists(),
        "structure": expected,
        "initialized": expected["Rakefile"] and expected["config/style.md"],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Preflight environment checker for make-an-anime (no paid calls).")
    parser.add_argument("--project", default=None, help="Optional initialized anime project directory to inspect")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    args = parser.parse_args()

    sys_name = platform.system()
    is_win = sys_name == "Windows"
    is_mac = sys_name == "Darwin"

    tools = [
        check_tool(
            "ruby",
            True,
            ["ruby"],
            ["-v"],
            min_ver=(3, 2),
            install_hint="Windows: winget install -e --id RubyInstallerTeam.RubyWithDevKit.3.3 | macOS: brew install ruby" if is_win else "Install Ruby 3.2+",
        ),
        check_tool(
            "bundle",
            True,
            ["bundle", "bundler"],
            ["-v"],
            install_hint="Installed with Ruby / gem install bundler",
        ),
        check_tool(
            "ffmpeg",
            True,
            ["ffmpeg"],
            ["-version"],
            install_hint="Windows: winget install -e --id Gyan.FFmpeg | macOS: brew install ffmpeg",
        ),
        check_tool(
            "ffprobe",
            True,
            ["ffprobe"],
            ["-version"],
            install_hint="Installed alongside FFmpeg",
        ),
        check_tool(
            "imagemagick",
            True,
            ["magick"] if is_win else ["magick", "convert"],
            ["-version"],
            install_hint="Windows: winget install -e --id ImageMagick.ImageMagick | macOS: brew install imagemagick",
        ),
        check_tool(
            "node",
            True,
            ["node"],
            ["-v"],
            min_ver=(22, 12),
            install_hint="Windows: winget install -e --id OpenJS.NodeJS.LTS | macOS: brew install node",
        ),
        check_tool(
            "python",
            True,
            ["python", "python3"],
            ["--version"],
            min_ver=(3, 10),
            install_hint="Install Python 3.10+",
        ),
    ]

    browser_path = find_browser()
    tools.append({
        "name": "chrome_or_edge",
        "required": True,
        "status": "ok" if browser_path else "missing",
        "path": browser_path,
        "detail": browser_path if browser_path else "Install Google Chrome for headless p5 title/subtitle rendering",
    })

    swift_tool = check_tool(
        "swift_vfx",
        False,
        ["swift"],
        ["--version"],
        min_ver=(5, 9),
        install_hint="Optional: macOS 14+ & Swift 5.9+ only (Core Image VFX pass; skipped cleanly on Windows/Linux)",
    )
    if not is_mac and swift_tool["status"] == "missing":
        swift_tool["status"] = "skipped_os"
        swift_tool["detail"] = f"Optional macOS-only Swift Core Image VFX pass (host OS: {sys_name}; finish via p5 overlay + sfx:mix)"
    tools.append(swift_tool)

    py_pkgs = {
        "numpy": check_py_module("numpy"),
        "PIL": check_py_module("PIL"),
    }

    # Boolean credential presence ONLY (never read or print value)
    fal_env_configured = bool(os.environ.get("FAL_AI_API_KEY_PLUGIN") or os.environ.get("FAL_AI_API_KEY"))

    missing_required = [t["name"] for t in tools if t["required"] and t["status"] != "ok"]
    ready_for_local_pipeline = len(missing_required) == 0
    ready_for_fal_generation = ready_for_local_pipeline and fal_env_configured

    payload = {
        "os": sys_name,
        "python_version": platform.python_version(),
        "ready_for_local_pipeline": ready_for_local_pipeline,
        "ready_for_fal_generation": ready_for_fal_generation,
        "fal_api_key_configured": fal_env_configured,
        "missing_required_tools": missing_required,
        "python_optional_media_pkgs": py_pkgs,
        "tools": tools,
    }
    if args.project:
        payload["project"] = inspect_project(Path(args.project))

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"make-an-anime Preflight ({sys_name}, Python {platform.python_version()})")
        for t in tools:
            req_tag = "REQ" if t["required"] else "OPT"
            print(f"  [{t['status'].upper():<10}] ({req_tag}) {t['name']:<14}: {t['detail']}")
        print(f"  [{'OK' if fal_env_configured else 'MISSING':<10}] (API) {'FAL_AI_API_KEY':<14}: {'configured in env' if fal_env_configured else 'not set in env (required only after plan:approve for paid Fal tasks)'}")
        print(f"  Python media pkgs (venv): numpy={py_pkgs['numpy']}, Pillow={py_pkgs['PIL']}")
        if missing_required:
            print(f"STATUS: MISSING REQUIRED TOOLS -> {', '.join(missing_required)}")
        elif not fal_env_configured:
            print("STATUS: LOCAL TOOLS READY (set FAL_AI_API_KEY in terminal env before paid Fal tasks)")
        else:
            print("STATUS: READY FOR FULL PRODUCTION")
        if args.project:
            proj = payload["project"]
            print(f"Project ({proj['path']}): initialized={proj['initialized']}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
