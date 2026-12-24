#!/usr/bin/env python3
"""
CPU-safe helper CLI for the Unlimited SVG skill (baidu/Unlimited-SVG).

Stdlib-only subcommands (zero external dependencies):
  - recommend-temp : Return upstream-aligned temperature and decoding settings by image kind
  - extract        : Extract <svg>...</svg> from raw model text, validate XML, and report stats
  - validate       : Strictly validate an .svg file and summarize vector complexity
  - probe          : Health-check a running vLLM Unlimited-SVG server (/v1/models)

Optional Pillow subcommand:
  - prep           : Preprocess any raster image with upstream EXIF transpose,
                     alpha-to-white flatten, and 2048x2048 gray-pad (no tiling)
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

SVG_PATTERN = re.compile(r"<svg\b.*?</svg>", re.DOTALL | re.IGNORECASE)
GEOMETRY_TAGS = ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "text", "g", "defs", "use")

TEMP_PROFILES = {
    "cad": {
        "category": "technical",
        "recommended_temperature": 0.0,
        "safe_range": [0.0, 0.2],
        "do_sample": False,
        "notes": "Keep greedy (0.0) or <= 0.2 for exact geometry, dimensions, and labels.",
    },
    "diagram": {
        "category": "technical",
        "recommended_temperature": 0.0,
        "safe_range": [0.0, 0.3],
        "do_sample": False,
        "notes": "Low temperature preserves arrows, boxes, and crisp small text.",
    },
    "chart": {
        "category": "technical",
        "recommended_temperature": 0.0,
        "safe_range": [0.0, 0.3],
        "do_sample": False,
        "notes": "Keep low (0.0-0.3) so axes, ticks, and legend labels stay aligned.",
    },
    "ui": {
        "category": "technical",
        "recommended_temperature": 0.1,
        "safe_range": [0.0, 0.3],
        "do_sample": False,
        "notes": "Keep low (0.0-0.3) to preserve layout alignment and sharp rectangular bounds.",
    },
    "logo": {
        "category": "graphic",
        "recommended_temperature": 0.1,
        "safe_range": [0.0, 0.3],
        "do_sample": False,
        "notes": "Low temperature keeps clean curves; consider logo-design skill if creating a brand logo from scratch.",
    },
    "icon": {
        "category": "graphic",
        "recommended_temperature": 0.0,
        "safe_range": [0.0, 0.2],
        "do_sample": False,
        "notes": "Greedy decoding works best for compact geometric icons.",
    },
    "illustration": {
        "category": "artistic",
        "recommended_temperature": 0.4,
        "safe_range": [0.3, 0.6],
        "do_sample": True,
        "notes": "Moderate sampling balances shape consistency with expressive strokes.",
    },
    "photo": {
        "category": "natural",
        "recommended_temperature": 0.6,
        "safe_range": [0.5, 0.8],
        "do_sample": True,
        "notes": "Higher temperature (0.5-0.8) avoids repetitive stroke loops in natural textures.",
    },
    "scene": {
        "category": "natural",
        "recommended_temperature": 0.6,
        "safe_range": [0.5, 0.8],
        "do_sample": True,
        "notes": "Higher temperature (0.5-0.8) encourages varied strokes across complex scenes.",
    },
}


def _strip_ns(tag: str) -> str:
    if "}" in tag:
        return tag.split("}", 1)[1].lower()
    return tag.lower()


def analyze_svg(svg_text: str) -> dict:
    root = ET.fromstring(svg_text)
    root_name = _strip_ns(root.tag)
    if root_name != "svg":
        raise ValueError(f"Root element is <{root_name}>, expected <svg>.")

    counts: Counter[str] = Counter()
    total_elements = 0
    for elem in root.iter():
        total_elements += 1
        counts[_strip_ns(elem.tag)] += 1

    geometry_breakdown = {tag: counts[tag] for tag in GEOMETRY_TAGS if counts[tag] > 0}
    drawable_count = sum(
        counts[t] for t in ("path", "rect", "circle", "ellipse", "polygon", "polyline", "line", "text", "image")
    )

    return {
        "valid_xml": True,
        "root_tag": root_name,
        "viewBox": root.attrib.get("viewBox"),
        "width": root.attrib.get("width"),
        "height": root.attrib.get("height"),
        "byte_size": len(svg_text.encode("utf-8")),
        "total_elements": total_elements,
        "drawable_elements": drawable_count,
        "element_counts": geometry_breakdown,
    }


def cmd_recommend_temp(args: argparse.Namespace) -> int:
    profile = TEMP_PROFILES[args.kind]
    payload = {
        "kind": args.kind,
        "model": "baidu/Unlimited-SVG",
        "prompt": "<image> SVG:",
        "canvas_size": 2048,
        "pad_color_rgb": [127, 127, 127],
        "alpha_background_rgb": [255, 255, 255],
        "crop_mode": False,
        "max_new_tokens": 30000,
        "no_repeat_ngram_size": 0,
        "repetition_penalty": 1,
        **profile,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        lo, hi = profile["safe_range"]
        print(f"Kind           : {args.kind} ({profile['category']})")
        print(f"Temperature    : {profile['recommended_temperature']} (safe range: {lo} - {hi})")
        print(f"Transformers   : do_sample={profile['do_sample']}, max_new_tokens=30000, no_repeat_ngram_size=0, repetition_penalty=1")
        print(f"vLLM           : temperature={profile['recommended_temperature']}, max_tokens=30000, repetition_penalty=1")
        print(f"Preprocessing  : EXIF transpose -> flatten alpha to white (255,255,255) -> pad 2048x2048 gray (127,127,127)")
        print(f"Note           : {profile['notes']}")
    return 0


def cmd_extract(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if not src.exists():
        print(f"ERROR: Input file not found: {src}", file=sys.stderr)
        return 1

    raw = src.read_text(encoding="utf-8", errors="replace")
    match = SVG_PATTERN.search(raw)
    if match is None:
        has_open = bool(re.search(r"<svg\b", raw, re.IGNORECASE))
        reason = (
            "Found opening <svg> tag without closing </svg> (output likely truncated; check max_new_tokens=30000 or raise temperature for natural scenes)."
            if has_open
            else "No <svg>...</svg> block found in input text."
        )
        if args.json:
            print(json.dumps({"ok": False, "error": reason, "source": str(src)}, indent=2))
        else:
            print(f"ERROR: {reason}", file=sys.stderr)
        return 2

    svg = match.group()
    try:
        stats = analyze_svg(svg)
    except Exception as exc:
        if args.json:
            print(json.dumps({"ok": False, "error": f"Invalid SVG XML: {exc}", "source": str(src)}, indent=2))
        else:
            print(f"ERROR: Extracted SVG failed XML validation: {exc}", file=sys.stderr)
        return 3

    out_path = Path(args.output) if args.output else None
    if out_path is not None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(svg, encoding="utf-8")

    result = {"ok": True, "source": str(src), "output": str(out_path) if out_path else None, **stats}
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"OK: Valid <svg> extracted ({stats['byte_size']} bytes, {stats['drawable_elements']} drawable elements)")
        if stats["viewBox"]:
            print(f"viewBox : {stats['viewBox']}")
        print(f"Counts  : {stats['element_counts']}")
        if out_path:
            print(f"Saved   : {out_path}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    src = Path(args.input)
    if not src.exists():
        print(f"ERROR: SVG file not found: {src}", file=sys.stderr)
        return 1

    svg_text = src.read_text(encoding="utf-8", errors="replace")
    try:
        stats = analyze_svg(svg_text)
    except Exception as exc:
        if args.json:
            print(json.dumps({"ok": False, "file": str(src), "error": str(exc)}, indent=2))
        else:
            print(f"FAIL: {src} is not valid SVG XML ({exc})", file=sys.stderr)
        return 2

    warnings = []
    if stats["drawable_elements"] == 0:
        warnings.append("SVG contains zero drawable elements (<path>, <rect>, <circle>, <text>, etc.).")
    if not stats["viewBox"] and not (stats["width"] and stats["height"]):
        warnings.append("SVG lacks both viewBox and explicit width/height attributes.")

    payload = {"ok": True, "file": str(src), "warnings": warnings, **stats}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"PASS: {src} ({stats['byte_size']} bytes, {stats['total_elements']} total / {stats['drawable_elements']} drawable elements)")
        if stats["viewBox"]:
            print(f"viewBox  : {stats['viewBox']}")
        print(f"Elements : {stats['element_counts']}")
        for w in warnings:
            print(f"WARN     : {w}")
    return 0


def cmd_probe(args: argparse.Namespace) -> int:
    base = args.base_url.rstrip("/")
    url = f"{base}/models"
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=args.timeout) as resp:
            status = resp.status
            body = json.loads(resp.read().decode("utf-8", errors="replace"))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        payload = {"ok": False, "url": url, "error": str(exc)}
        if args.json:
            print(json.dumps(payload, indent=2))
        else:
            print(f"UNREACHABLE: {url} ({exc})")
            print("Tip: Start vLLM on Linux BF16 GPU (port 10000) or use HF ZeroGPU Space:")
            print("     https://huggingface.co/spaces/akhaliq/Unlimited-SVG-ZeroGPU")
        return 1

    models = [m.get("id") for m in body.get("data", []) if isinstance(m, dict)]
    has_svg_model = any(m and "unlimited-svg" in m.lower() for m in models)
    payload = {
        "ok": True,
        "status": status,
        "url": url,
        "models": models,
        "has_unlimited_svg": has_svg_model,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"ONLINE ({status}): {url}")
        print(f"Models : {', '.join(models) if models else '(none listed)'}")
        if not has_svg_model:
            print("WARN   : Expected served model name 'Unlimited-SVG' was not listed.")
    return 0


def cmd_prep(args: argparse.Namespace) -> int:
    try:
        from PIL import Image, ImageOps
    except ImportError:
        print(
            "ERROR: Pillow is required for 'prep' (not needed for recommend-temp/extract/validate/probe).\n"
            "Install with: uv pip install pillow==13.0.0  (or pip install pillow)",
            file=sys.stderr,
        )
        return 1

    src = Path(args.input)
    out = Path(args.output)
    if not src.exists():
        print(f"ERROR: Image file not found: {src}", file=sys.stderr)
        return 1

    with Image.open(src) as img:
        orig_size = img.size
        orig_mode = img.mode
        transposed = ImageOps.exif_transpose(img)
        if transposed.mode in ("RGBA", "LA", "PA") or "transparency" in transposed.info:
            rgba = transposed.convert("RGBA")
            white = Image.new("RGB", rgba.size, (255, 255, 255))
            white.paste(rgba, mask=rgba.getchannel("A"))
            flattened = white
            had_alpha = True
        else:
            flattened = transposed.convert("RGB")
            had_alpha = False

        padded = ImageOps.pad(
            flattened,
            (args.size, args.size),
            method=Image.Resampling.BICUBIC,
            color=(127, 127, 127),
        )
        out.parent.mkdir(parents=True, exist_ok=True)
        padded.save(out, format="PNG")

    payload = {
        "ok": True,
        "input": str(src),
        "output": str(out),
        "original_size": list(orig_size),
        "original_mode": orig_mode,
        "alpha_flattened_to_white": had_alpha,
        "output_size": [args.size, args.size],
        "pad_color_rgb": [127, 127, 127],
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"OK: Saved {args.size}x{args.size} prepared PNG -> {out} (from {orig_size[0]}x{orig_size[1]} {orig_mode}, alpha_flattened={had_alpha})")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Unlimited SVG (baidu/Unlimited-SVG) CPU-safe helper CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_temp = sub.add_parser("recommend-temp", help="Recommend temperature and decoding flags by image type")
    p_temp.add_argument("--kind", choices=sorted(TEMP_PROFILES.keys()), required=True)
    p_temp.add_argument("--json", action="store_true")
    p_temp.set_defaults(func=cmd_recommend_temp)

    p_ext = sub.add_parser("extract", help="Extract and validate <svg>...</svg> from raw model text output")
    p_ext.add_argument("input", help="Path to raw text output (e.g., output.txt)")
    p_ext.add_argument("-o", "--output", help="Optional path to write validated .svg file")
    p_ext.add_argument("--json", action="store_true")
    p_ext.set_defaults(func=cmd_extract)

    p_val = sub.add_parser("validate", help="Validate an existing .svg file and report vector stats")
    p_val.add_argument("input", help="Path to .svg file")
    p_val.add_argument("--json", action="store_true")
    p_val.set_defaults(func=cmd_validate)

    p_probe = sub.add_parser("probe", help="Probe a vLLM Unlimited-SVG OpenAI-compatible server")
    p_probe.add_argument("--base-url", default="http://127.0.0.1:10000/v1")
    p_probe.add_argument("--timeout", type=float, default=5.0)
    p_probe.add_argument("--json", action="store_true")
    p_probe.set_defaults(func=cmd_probe)

    p_prep = sub.add_parser("prep", help="Preprocess an image to 2048x2048 white-alpha gray-pad PNG (requires Pillow)")
    p_prep.add_argument("input", help="Input raster image path")
    p_prep.add_argument("-o", "--output", required=True, help="Output prepared PNG path")
    p_prep.add_argument("--size", type=int, default=2048, help="Target square canvas size (default: 2048)")
    p_prep.add_argument("--json", action="store_true")
    p_prep.set_defaults(func=cmd_prep)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
