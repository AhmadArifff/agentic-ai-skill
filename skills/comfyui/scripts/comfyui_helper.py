#!/usr/bin/env python3
"""
ComfyUI local/remote helper CLI (zero third-party dependencies, Python 3 stdlib only).

Subcommands:
  probe-server          Probe /system_stats, /queue, and optional /object_info/<Node>.
  validate-workflow     Validate a ComfyUI JSON file (API Prompt vs Canvas UI, dangling links, models).
  extract-png-workflow  Extract embedded 'prompt' and 'workflow' JSON from a ComfyUI-generated PNG.
  check-model-paths     Validate extra_model_paths.yaml keys and optional local folder existence.
"""

from __future__ import annotations

import argparse
import json
import struct
import sys
import urllib.error
import urllib.parse
import urllib.request
import zlib
from pathlib import Path
from typing import Any


MODEL_INPUT_KEYS = {
    "ckpt_name",
    "unet_name",
    "vae_name",
    "lora_name",
    "clip_name",
    "clip_name1",
    "clip_name2",
    "clip_name3",
    "control_net_name",
    "model_name",
    "style_model_name",
    "upscale_model",
    "audio_encoder_name",
}

KNOWN_OUTPUT_NODES = {
    "SaveImage",
    "PreviewImage",
    "SaveAnimatedWEBP",
    "SaveAnimatedPNG",
    "SaveAudio",
    "SaveAudioMP3",
    "SaveAudioOpus",
    "SaveWEBM",
    "SaveVideo",
    "VHS_VideoCombine",
    "SaveGLB",
}

CANONICAL_MODEL_PATH_KEYS = {
    "base_path",
    "is_default",
    "checkpoints",
    "configs",
    "loras",
    "vae",
    "text_encoders",
    "clip",
    "diffusion_models",
    "unet",
    "clip_vision",
    "style_models",
    "embeddings",
    "diffusers",
    "vae_approx",
    "controlnet",
    "gligen",
    "upscale_models",
    "latent_upscale_models",
    "custom_nodes",
    "datasets",
    "hypernetworks",
    "photomaker",
    "classifiers",
    "model_patches",
    "audio_encoders",
    "background_removal",
    "frame_interpolation",
    "geometry_estimation",
    "optical_flow",
    "detection",
}

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


def _http_get_json(url: str, timeout: float) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                body: Any = json.loads(raw)
            except json.JSONDecodeError:
                body = raw
            return {"ok": True, "status": resp.status, "body": body}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        return {"ok": False, "status": exc.code, "error": str(exc.reason), "body": raw[:400]}
    except Exception as exc:  # noqa: BLE001 - network boundary
        return {"ok": False, "status": None, "error": str(exc), "body": None}


def cmd_probe_server(args: argparse.Namespace) -> int:
    base = args.url.rstrip("/")
    endpoints = ["/system_stats", "/queue"]
    if args.node:
        endpoints.append(f"/object_info/{urllib.parse.quote(args.node, safe='')}")

    results: dict[str, Any] = {}
    all_ok = True
    for ep in endpoints:
        res = _http_get_json(f"{base}{ep}", args.timeout)
        results[ep] = res
        if not res["ok"]:
            all_ok = False

    summary: dict[str, Any] = {
        "ok": all_ok,
        "base_url": base,
        "endpoints": results,
    }
    if not all_ok:
        summary["hint"] = (
            "Could not reach ComfyUI server. Confirm Comfy Desktop or `python main.py` is running on this URL."
        )
    print(json.dumps(summary, indent=2))
    return 0 if all_ok else 1


def _is_link_ref(value: Any) -> bool:
    return (
        isinstance(value, list)
        and len(value) == 2
        and isinstance(value[0], str)
        and isinstance(value[1], int)
        and not isinstance(value[1], bool)
    )


def _detect_cycle(adj: dict[str, list[str]]) -> list[str]:
    visited: dict[str, int] = {}
    stack: list[str] = []

    def dfs(node: str) -> list[str]:
        visited[node] = 1
        stack.append(node)
        for nxt in adj.get(node, []):
            state = visited.get(nxt, 0)
            if state == 1:
                idx = stack.index(nxt)
                return stack[idx:] + [nxt]
            if state == 0 and nxt in adj:
                cyc = dfs(nxt)
                if cyc:
                    return cyc
        stack.pop()
        visited[node] = 2
        return []

    for nid in adj:
        if visited.get(nid, 0) == 0:
            cyc = dfs(nid)
            if cyc:
                return cyc
    return []


def cmd_validate_workflow(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {target}"}, indent=2))
        return 2

    try:
        data = json.loads(target.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(json.dumps({"ok": False, "error": f"Invalid JSON: {exc}"}, indent=2))
        return 2

    if not isinstance(data, dict):
        print(json.dumps({"ok": False, "error": "Workflow JSON root must be an object."}, indent=2))
        return 2

    # Unwrap {"prompt": {...}} envelope if present
    if "prompt" in data and isinstance(data["prompt"], dict) and "nodes" not in data:
        data = data["prompt"]

    errors: list[str] = []
    warnings: list[str] = []

    # Detect Canvas UI workflow export
    if isinstance(data.get("nodes"), list) and ("links" in data or "version" in data or "last_node_id" in data):
        nodes = data["nodes"]
        node_types = sorted({str(n.get("type", "unknown")) for n in nodes if isinstance(n, dict)})
        warnings.append(
            "This file is a ComfyUI Canvas UI workflow (nodes/links), NOT an API Prompt Graph. "
            "Export via 'File -> Export (API)' before sending to POST /prompt."
        )
        ok = not args.require_api
        if args.require_api:
            errors.append("--require-api specified, but file is a Canvas UI workflow.")
        report = {
            "ok": ok,
            "path": str(target),
            "detected_format": "canvas-ui-workflow",
            "node_count": len(nodes),
            "link_count": len(data.get("links", [])) if isinstance(data.get("links"), list) else 0,
            "node_types": node_types,
            "warnings": warnings,
            "errors": errors,
        }
        print(json.dumps(report, indent=2))
        return 0 if ok else 1

    # Validate API Prompt Graph
    node_ids = set(data.keys())
    class_types: set[str] = set()
    output_nodes: list[str] = []
    models_referenced: dict[str, list[str]] = {}
    adj: dict[str, list[str]] = {nid: [] for nid in node_ids}
    link_count = 0

    if not node_ids:
        errors.append("API Prompt Graph contains zero nodes.")

    for nid, node in data.items():
        if not isinstance(node, dict):
            errors.append(f"Node '{nid}' must be a JSON object.")
            continue
        ctype = node.get("class_type")
        inputs = node.get("inputs")
        if not isinstance(ctype, str) or not ctype.strip():
            errors.append(f"Node '{nid}' is missing a valid string 'class_type'.")
        else:
            class_types.add(ctype)
            if ctype in KNOWN_OUTPUT_NODES or ctype.startswith("Save") or ctype.startswith("Preview"):
                output_nodes.append(f"{nid}:{ctype}")
        if not isinstance(inputs, dict):
            errors.append(f"Node '{nid}' is missing a dict 'inputs' object.")
            continue

        for key, val in inputs.items():
            if _is_link_ref(val):
                src_id, slot_idx = val[0], val[1]
                link_count += 1
                if slot_idx < 0:
                    errors.append(f"Node '{nid}' input '{key}' has negative output slot index {slot_idx}.")
                if src_id not in node_ids:
                    errors.append(f"Node '{nid}' input '{key}' references missing node ID '{src_id}'.")
                elif src_id == nid:
                    errors.append(f"Node '{nid}' input '{key}' has a self-loop reference.")
                else:
                    adj[src_id].append(nid)
            elif key in MODEL_INPUT_KEYS and isinstance(val, str) and val.strip():
                models_referenced.setdefault(key, [])
                if val not in models_referenced[key]:
                    models_referenced[key].append(val)

    cycle = _detect_cycle(adj)
    if cycle:
        errors.append(f"Graph contains a cycle: {' -> '.join(cycle)}")
    if not output_nodes:
        warnings.append("No recognized Save/Preview output node detected; verify your graph writes or previews output.")

    report = {
        "ok": len(errors) == 0,
        "path": str(target),
        "detected_format": "api-prompt-graph",
        "node_count": len(node_ids),
        "link_count": link_count,
        "class_types": sorted(class_types),
        "output_nodes": output_nodes,
        "models_referenced": models_referenced,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


def _parse_png_text_chunks(png_bytes: bytes) -> dict[str, str]:
    if not png_bytes.startswith(PNG_SIGNATURE):
        raise ValueError("Input file does not have a valid PNG signature.")
    pos = len(PNG_SIGNATURE)
    chunks: dict[str, str] = {}

    while pos + 8 <= len(png_bytes):
        length, ctype = struct.unpack(">I4s", png_bytes[pos : pos + 8])
        pos += 8
        data_end = pos + length
        if data_end + 4 > len(png_bytes):
            break
        data = png_bytes[pos:data_end]
        pos = data_end + 4  # skip CRC

        if ctype == b"tEXt" and b"\x00" in data:
            key_b, val_b = data.split(b"\x00", 1)
            chunks[key_b.decode("latin-1")] = val_b.decode("utf-8", errors="replace")
        elif ctype == b"zTXt" and b"\x00" in data:
            key_b, rest = data.split(b"\x00", 1)
            if len(rest) >= 2 and rest[0] == 0:
                val = zlib.decompress(rest[1:]).decode("utf-8", errors="replace")
                chunks[key_b.decode("latin-1")] = val
        elif ctype == b"iTXt" and b"\x00" in data:
            parts = data.split(b"\x00", 1)
            key = parts[0].decode("latin-1")
            rest = parts[1]
            if len(rest) >= 2:
                comp_flag = rest[0]
                after_flags = rest[2:]
                sub = after_flags.split(b"\x00", 2)
                if len(sub) == 3:
                    raw_text = sub[2]
                    if comp_flag == 1:
                        raw_text = zlib.decompress(raw_text)
                    chunks[key] = raw_text.decode("utf-8", errors="replace")
        elif ctype == b"IEND":
            break
    return chunks


def cmd_extract_png_workflow(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {target}"}, indent=2))
        return 2

    try:
        chunks = _parse_png_text_chunks(target.read_bytes())
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": str(exc)}, indent=2))
        return 2

    found: dict[str, Any] = {}
    written: dict[str, str] = {}
    for key, out_arg in (("prompt", args.out_prompt), ("workflow", args.out_workflow)):
        if key in chunks:
            try:
                parsed = json.loads(chunks[key])
                found[key] = {
                    "present": True,
                    "top_level_keys": len(parsed) if isinstance(parsed, dict) else None,
                }
                if out_arg:
                    out_path = Path(out_arg)
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_text(json.dumps(parsed, indent=2), encoding="utf-8")
                    written[key] = str(out_path)
            except json.JSONDecodeError:
                found[key] = {"present": True, "valid_json": False}
        else:
            found[key] = {"present": False}

    has_any = any(v.get("present") for v in found.values())
    report = {
        "ok": has_any,
        "path": str(target),
        "text_chunk_keys": sorted(chunks.keys()),
        "extracted": found,
        "written_files": written,
    }
    if not has_any:
        report["hint"] = "No 'prompt' or 'workflow' metadata found (image may be non-ComfyUI or saved with --disable-metadata)."
    print(json.dumps(report, indent=2))
    return 0 if has_any else 1


def _parse_simple_model_paths_yaml(text: str) -> dict[str, dict[str, Any]]:
    sections: dict[str, dict[str, Any]] = {}
    current_section: str | None = None
    multiline_key: str | None = None
    multiline_indent = 0

    for raw_line in text.splitlines():
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw_line) - len(raw_line.lstrip(" "))

        if multiline_key is not None and current_section is not None:
            if indent > multiline_indent:
                sections[current_section][multiline_key].append(stripped)
                continue
            multiline_key = None

        if indent == 0 and stripped.endswith(":"):
            current_section = stripped[:-1].strip()
            sections[current_section] = {}
            continue

        if current_section is not None and ":" in stripped:
            key, val = stripped.split(":", 1)
            key = key.strip()
            val = val.strip()
            if val == "|":
                sections[current_section][key] = []
                multiline_key = key
                multiline_indent = indent
            else:
                sections[current_section][key] = val.strip("\"'")

    return sections


def cmd_check_model_paths(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {target}"}, indent=2))
        return 2

    sections = _parse_simple_model_paths_yaml(target.read_text(encoding="utf-8", errors="replace"))
    warnings: list[str] = []
    errors: list[str] = []
    summary: dict[str, Any] = {}

    if not sections:
        errors.append("No active sections found (all lines may still be commented out with '#').")

    for sec_name, cfg in sections.items():
        base_path_str = str(cfg.get("base_path", "")).strip()
        unknown_keys = sorted(k for k in cfg if k not in CANONICAL_MODEL_PATH_KEYS)
        if unknown_keys:
            warnings.append(f"Section '{sec_name}' has non-standard keys: {', '.join(unknown_keys)}")

        missing_paths: list[str] = []
        mapped_count = 0
        for key, val in cfg.items():
            if key in ("base_path", "is_default"):
                continue
            paths = val if isinstance(val, list) else [val]
            for rel in paths:
                if not rel:
                    continue
                mapped_count += 1
                if args.check_exists:
                    p = Path(rel)
                    if not p.is_absolute() and base_path_str:
                        p = Path(base_path_str) / p
                    if not p.exists():
                        missing_paths.append(f"{key} -> {p}")

        if args.check_exists and missing_paths:
            errors.append(f"Section '{sec_name}' has missing paths: {', '.join(missing_paths)}")

        summary[sec_name] = {
            "base_path": base_path_str or None,
            "is_default": str(cfg.get("is_default", "")).lower() == "true",
            "mapped_entries": mapped_count,
            "unknown_keys": unknown_keys,
            "missing_paths": missing_paths,
        }

    report = {
        "ok": len(errors) == 0,
        "path": str(target),
        "sections": summary,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="comfyui_helper.py",
        description="Zero-dependency ComfyUI server probe, workflow validator, PNG metadata extractor, and model-path checker.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_probe = sub.add_parser("probe-server", help="Probe /system_stats, /queue, and optional /object_info/<Node>.")
    p_probe.add_argument("--url", default="http://127.0.0.1:8188", help="ComfyUI server URL (default: http://127.0.0.1:8188)")
    p_probe.add_argument("--node", default="", help="Optional node class_type to verify via /object_info/<node>")
    p_probe.add_argument("--timeout", type=float, default=5.0, help="HTTP timeout in seconds (default: 5.0)")
    p_probe.set_defaults(func=cmd_probe_server)

    p_val = sub.add_parser("validate-workflow", help="Validate a ComfyUI API Prompt or Canvas UI workflow JSON file.")
    p_val.add_argument("path", help="Path to workflow .json file")
    p_val.add_argument("--require-api", action="store_true", help="Fail if file is a Canvas UI export rather than API Prompt JSON")
    p_val.set_defaults(func=cmd_validate_workflow)

    p_png = sub.add_parser("extract-png-workflow", help="Extract embedded ComfyUI prompt/workflow JSON from a PNG image.")
    p_png.add_argument("path", help="Path to ComfyUI-generated .png file")
    p_png.add_argument("--out-prompt", default="", help="Optional output path to save extracted API prompt JSON")
    p_png.add_argument("--out-workflow", default="", help="Optional output path to save extracted UI workflow JSON")
    p_png.set_defaults(func=cmd_extract_png_workflow)

    p_paths = sub.add_parser("check-model-paths", help="Validate extra_model_paths.yaml keys and optional folder existence.")
    p_paths.add_argument("path", help="Path to extra_model_paths.yaml")
    p_paths.add_argument("--check-exists", action="store_true", help="Verify mapped directories exist on local disk")
    p_paths.set_defaults(func=cmd_check_model_paths)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
