#!/usr/bin/env python3
"""
videomd_helper.py - Zero-dependency Python stdlib helper for the rea-video skill.

Commands:
  preflight        Check rea-video CLI, videomd CLI, FFmpeg/FFprobe, Chrome/Edge,
                   Python 3.10+, and boolean VLM env key readiness (never prints keys)
  probe            Offline ffprobe metadata forensics on a video (codecs, fps,
                   duration, AIGC/C2PA/editor encoder signatures)
  inspect-videomd  Layer-by-layer reader & validator for a VIDEO.md breakdown folder
                   (card, overview/map, timeline, per-shot files without 190k JSON bloat)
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

SIGNATURE_HINTS = {
    "aigc": "Explicit AIGC metadata tag",
    "c2pa": "C2PA content credentials / provenance tag",
    "sora": "Sora AI video signature",
    "kling": "Kling AI video signature",
    "minimax": "MiniMax / Hailuo AI signature",
    "hailuo": "MiniMax / Hailuo AI signature",
    "seedance": "ByteDance Seedance / Jimeng signature",
    "jimeng": "ByteDance Jimeng AI signature",
    "runway": "Runway AI video signature",
    "capcut": "CapCut / JianYing editor signature",
    "jianying": "JianYing / CapCut editor signature",
    "premiere": "Adobe Premiere Pro export",
    "davinci": "DaVinci Resolve export",
    "after effects": "Adobe After Effects export",
    "remotion": "Remotion code-rendered video",
    "blender": "Blender 3D render signature",
    "lavf": "FFmpeg / libavformat muxer (common in platform re-encodes & code renders)",
    "com.apple.quicktime": "Apple / iPhone / QuickTime camera or export metadata",
}


def run_first_line(cmd: list[str]) -> str | None:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=6, check=False)
        out = (p.stdout or p.stderr or "").strip()
        return out.splitlines()[0].strip() if out else None
    except Exception:
        return None


def find_chrome_or_edge() -> str | None:
    env_chrome = os.environ.get("REA_CHROME")
    if env_chrome and Path(env_chrome).exists():
        return env_chrome
    for name in ("chrome", "google-chrome", "chromium", "msedge"):
        found = shutil.which(name)
        if found:
            return found
    if platform.system() == "Windows":
        candidates = [
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("LOCALAPPDATA", "")) / "Google/Chrome/Application/chrome.exe",
            Path(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)")) / "Microsoft/Edge/Application/msedge.exe",
            Path(os.environ.get("PROGRAMFILES", r"C:\Program Files")) / "Microsoft/Edge/Application/msedge.exe",
        ]
        for c in candidates:
            if c.exists():
                return str(c)
    elif platform.system() == "Darwin":
        mac = Path("/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
        if mac.exists():
            return str(mac)
    return None


def cmd_preflight(args: argparse.Namespace) -> int:
    def check_bin(name: str, bins: list[str], ver_args: list[str], required: bool, hint: str) -> dict:
        found = next((shutil.which(b) for b in bins if shutil.which(b)), None)
        if not found:
            return {"name": name, "required": required, "status": "missing", "path": None, "detail": hint}
        ver = run_first_line([found] + ver_args) or found
        return {"name": name, "required": required, "status": "ok", "path": found, "detail": ver[:95]}

    is_win = platform.system() == "Windows"
    py_ok = sys.version_info >= (3, 10)
    tools = [
        {
            "name": "python",
            "required": True,
            "status": "ok" if py_ok else "outdated",
            "path": sys.executable,
            "detail": f"Python {platform.python_version()} (requires >= 3.10)",
        },
        check_bin(
            "ffmpeg",
            ["ffmpeg"],
            ["-version"],
            True,
            "Windows: winget install -e --id Gyan.FFmpeg | macOS: brew install ffmpeg" if is_win else "Install ffmpeg",
        ),
        check_bin("ffprobe", ["ffprobe"], ["-version"], True, "Installed alongside FFmpeg"),
        check_bin(
            "rea-video",
            ["rea-video"],
            ["--help"],
            True,
            'Install CLI: pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video" && rea-video prefs lang en',
        ),
        check_bin("videomd", ["videomd"], ["--help"], False, "Optional standalone validator: pip install videomd"),
    ]
    browser = find_chrome_or_edge()
    tools.append({
        "name": "chrome_or_edge",
        "required": False,
        "status": "ok" if browser else "missing",
        "path": browser,
        "detail": browser if browser else "Optional: needed only for `rea-video pdf` export (set REA_CHROME if custom path)",
    })

    # Boolean credential presence ONLY (never read or print secret values)
    vlm_env = {
        "GEMINI_API_KEY": bool(os.environ.get("GEMINI_API_KEY")),
        "REA_VLM_API_KEY": bool(os.environ.get("REA_VLM_API_KEY")),
        "REA_VLM_BASE_URL_set": bool(os.environ.get("REA_VLM_BASE_URL")),
    }
    vlm_configured = vlm_env["GEMINI_API_KEY"] or (vlm_env["REA_VLM_API_KEY"] and vlm_env["REA_VLM_BASE_URL_set"])

    missing_req = [t["name"] for t in tools if t["required"] and t["status"] != "ok"]
    payload = {
        "os": platform.system(),
        "ready_for_offline_decompose": len(missing_req) == 0,
        "vlm_env_configured": vlm_configured,
        "vlm_env_flags": vlm_env,
        "missing_required": missing_req,
        "tools": tools,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"rea-video Preflight ({platform.system()}, Python {platform.python_version()})")
        for t in tools:
            tag = "REQ" if t["required"] else "OPT"
            print(f"  [{t['status'].upper():<8}] ({tag}) {t['name']:<15}: {t['detail']}")
        print(f"  [{'OK' if vlm_configured else 'OFFLINE':<8}] (OPT) {'VLM_ENV':<15}: {'configured in env' if vlm_configured else 'not set (tools-only offline + agent image review still works)'}")
        if missing_req:
            print(f"STATUS: MISSING REQUIRED -> {', '.join(missing_req)}")
        else:
            print("STATUS: READY FOR DECOMPOSE")
    return 0


def parse_fps(rate_str: str | None) -> float | None:
    if not rate_str or rate_str in ("0/0", "N/A"):
        return None
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            d = float(den)
            return round(float(num) / d, 3) if d else None
        except ValueError:
            return None
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return None


def cmd_probe(args: argparse.Namespace) -> int:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        print("ERROR: ffprobe not found on PATH.", file=sys.stderr)
        return 1
    video_path = Path(args.video).resolve()
    if not video_path.exists():
        print(f"ERROR: Video file not found: {video_path}", file=sys.stderr)
        return 1

    proc = subprocess.run(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(video_path)],
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if proc.returncode != 0:
        print(f"ERROR: ffprobe failed (exit {proc.returncode}): {proc.stderr.strip()}", file=sys.stderr)
        return 1

    data = json.loads(proc.stdout)
    fmt = data.get("format", {})
    streams = data.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    all_tags = {}
    for k, v in (fmt.get("tags") or {}).items():
        all_tags[f"format.{k}"] = str(v)
    for idx, s in enumerate(streams):
        for k, v in (s.get("tags") or {}).items():
            all_tags[f"stream{idx}.{k}"] = str(v)

    blob = json.dumps(all_tags, ensure_ascii=False).lower()
    clues = []
    for needle, meaning in SIGNATURE_HINTS.items():
        if needle in blob:
            clues.append({"signal": needle, "meaning": meaning})

    fps = parse_fps(v_stream.get("avg_frame_rate") if v_stream else None)
    r_fps = parse_fps(v_stream.get("r_frame_rate") if v_stream else None)
    if fps is not None and abs(fps - 24.0) < 0.2:
        clues.append({"signal": f"fps={fps}", "meaning": "24fps cadence (common in AI video models & cinema renders; verify visually)"})
    elif fps is not None and abs(fps - 16.0) < 0.2:
        clues.append({"signal": f"fps={fps}", "meaning": "16fps cadence (strong hint of diffusion video generator like Wan/LTX)"})

    summary = {
        "file": str(video_path),
        "size_bytes": int(fmt.get("size", video_path.stat().st_size)),
        "duration_sec": round(float(fmt.get("duration", 0.0)), 3),
        "bit_rate": int(fmt["bit_rate"]) if str(fmt.get("bit_rate", "")).isdigit() else None,
        "video": {
            "codec": v_stream.get("codec_name"),
            "width": v_stream.get("width"),
            "height": v_stream.get("height"),
            "pix_fmt": v_stream.get("pix_fmt"),
            "avg_fps": fps,
            "r_fps": r_fps,
        } if v_stream else None,
        "audio": {
            "codec": a_stream.get("codec_name"),
            "sample_rate": a_stream.get("sample_rate"),
            "channels": a_stream.get("channels"),
        } if a_stream else None,
        "tags": all_tags,
        "metadata_clues": clues,
        "note": "Metadata probe is a fast pre-screen only; run `rea-video decompose` + visual review for full shot-by-shot forensics.",
    }

    if args.json:
        print(json.dumps(summary, indent=2, ensure_ascii=False))
    else:
        v = summary["video"] or {}
        a = summary["audio"] or {}
        print(f"File    : {video_path.name} ({summary['duration_sec']}s, {summary['size_bytes']} bytes)")
        print(f"Video   : {v.get('codec')} {v.get('width')}x{v.get('height')} @{v.get('avg_fps')}fps ({v.get('pix_fmt')})")
        print(f"Audio   : {a.get('codec', 'none')} {a.get('sample_rate', '')}Hz ch={a.get('channels', 0)}")
        print(f"Clues   : {len(clues)} found")
        for c in clues:
            print(f"  - [{c['signal']}] {c['meaning']}")
    return 0


def split_frontmatter(text: str) -> tuple[str, str]:
    if not text.startswith("---"):
        return "", text
    lines = text.splitlines()
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return "", text
    return "\n".join(lines[1:end_idx]), "\n".join(lines[end_idx + 1 :]).lstrip("\n")


def cmd_inspect_videomd(args: argparse.Namespace) -> int:
    pkg_dir = Path(args.directory).resolve()
    vmd_path = pkg_dir / "VIDEO.md"
    if not vmd_path.exists():
        print(f"ERROR: VIDEO.md not found in {pkg_dir}", file=sys.stderr)
        return 1

    raw = vmd_path.read_text(encoding="utf-8", errors="replace")
    card, body = split_frontmatter(raw)
    video_sub = pkg_dir / "video"
    timeline_path = video_sub / "timeline.md"
    shots_dir = video_sub / "shots"

    topic_files = []
    if video_sub.is_dir():
        for f in sorted(video_sub.glob("*.md")):
            sz = f.stat().st_size
            topic_files.append({"path": f"video/{f.name}", "bytes": sz, "approx_tokens": max(1, sz // 4)})

    shot_files = []
    if shots_dir.is_dir():
        for f in sorted(shots_dir.glob("*.md")):
            shot_files.append(f.stem)

    issues = []
    if not card.strip():
        issues.append("VIDEO.md missing YAML frontmatter card")
    if not timeline_path.exists():
        issues.append("Missing video/timeline.md")

    result = {
        "directory": str(pkg_dir),
        "valid_structure": len(issues) == 0,
        "issues": issues,
        "video_md_bytes": len(raw.encode("utf-8")),
        "approx_card_tokens": max(1, len(card) // 4),
        "approx_body_tokens": max(1, len(body) // 4),
        "topic_files": topic_files,
        "shot_count": len(shot_files),
        "shots_sample": shot_files[:12],
    }

    if args.shot:
        shot_key = args.shot.strip()
        candidates = [
            shots_dir / f"{shot_key}.md",
            shots_dir / f"shot_{shot_key.zfill(3)}.md",
            shots_dir / f"{shot_key.zfill(3)}.md",
        ]
        found_shot = next((p for p in candidates if p.exists()), None)
        if not found_shot:
            print(f"ERROR: Shot file for '{shot_key}' not found in {shots_dir}", file=sys.stderr)
            return 1
        shot_text = found_shot.read_text(encoding="utf-8", errors="replace")
        if args.json:
            result["shot_file"] = str(found_shot)
            result["shot_content"] = shot_text
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(shot_text)
        return 0

    if args.layer == "card":
        if args.json:
            result["card"] = card
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(card or "(no YAML frontmatter card)")
        return 0
    if args.layer == "overview":
        if args.json:
            result["overview"] = body
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(body)
        return 0
    if args.layer == "timeline":
        if not timeline_path.exists():
            print(f"ERROR: {timeline_path} does not exist.", file=sys.stderr)
            return 1
        tl = timeline_path.read_text(encoding="utf-8", errors="replace")
        if args.json:
            result["timeline"] = tl
            print(json.dumps(result, indent=2, ensure_ascii=False))
        else:
            print(tl)
        return 0

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"VIDEO.md Package: {pkg_dir} ({'VALID' if result['valid_structure'] else 'INCOMPLETE'})")
        print(f"  VIDEO.md  : {result['video_md_bytes']} bytes (card ~{result['approx_card_tokens']} tok, body ~{result['approx_body_tokens']} tok)")
        print(f"  Topics    : {len(topic_files)} file(s) -> {', '.join(t['path'] for t in topic_files) or 'none'}")
        print(f"  Shot files: {len(shot_files)}")
        for iss in issues:
            print(f"  [WARN] {iss}")
    return 0 if result["valid_structure"] else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency preflight, ffprobe & VIDEO.md reader for rea-video.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pre = sub.add_parser("preflight", help="Check rea-video CLI, FFmpeg, Chrome/Edge, and VLM env flags")
    p_pre.add_argument("--json", action="store_true")

    p_probe = sub.add_parser("probe", help="Offline ffprobe metadata & AIGC/editor signature pre-screen")
    p_probe.add_argument("video", help="Path to local video file")
    p_probe.add_argument("--json", action="store_true")

    p_vmd = sub.add_parser("inspect-videomd", help="Read/validate a layered VIDEO.md breakdown package")
    p_vmd.add_argument("directory", help="Output folder containing VIDEO.md and video/")
    p_vmd.add_argument("--layer", choices=["map", "card", "overview", "timeline"], default="map")
    p_vmd.add_argument("--shot", default=None, help="Read one specific shot file (e.g. 001 or shot_001)")
    p_vmd.add_argument("--json", action="store_true")

    args = parser.parse_args()
    return {
        "preflight": cmd_preflight,
        "probe": cmd_probe,
        "inspect-videomd": cmd_inspect_videomd,
    }[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
