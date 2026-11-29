#!/usr/bin/env python3
"""
Edge0 local/remote helper CLI (zero third-party dependencies, Python 3 stdlib only).

Subcommands:
  probe-server      Probe /health, /v1/models, and /status on a local or LAN Edge0 server.
  check-model-json  Validate an Edge0 model directory, model.json, or Strata server config JSON.
  plan-memory       Estimate VRAM/RAM residency fit and print recommended launch flags.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any


DELEGATED_MODELS: dict[str, dict[str, Any]] = {
    "edge0-145b-q3k": {
        "alias": "edge0_145b",
        "expert_format": "q3k",
        "weights_gib": 40.81,
        "full_vram_gib": 23.14,
        "full_ram_gib": 31.28,
        "constrained_tested": (16.0, 20.0),
        "default_du": "q8",
        "needs_scales": True,
    },
    "edge0-145b-fp4": {
        "alias": "edge0_145b",
        "expert_format": "fp4",
        "weights_gib": 47.79,
        "full_vram_gib": 23.25,
        "full_ram_gib": 38.27,
        "constrained_tested": None,
        "default_du": "q8",
        "needs_scales": False,
    },
    "edge0-120b-q3k": {
        "alias": "edge0_120b",
        "expert_format": "q3k",
        "weights_gib": 27.98,
        "full_vram_gib": 22.93,
        "full_ram_gib": 18.40,
        "constrained_tested": (16.0, 20.0),
        "default_du": "q4",
        "needs_scales": True,
    },
    "edge0-120b-fp4": {
        "alias": "edge0_120b",
        "expert_format": "fp4",
        "weights_gib": 32.96,
        "full_vram_gib": 23.02,
        "full_ram_gib": 23.40,
        "constrained_tested": (16.0, 20.0),
        "default_du": "q4",
        "needs_scales": False,
    },
}

DELEGATED_BASE_FILES = [
    "model.json",
    "experts.bin",
    "labels.bin",
    "dense.bin",
    "index.txt",
    "native_experts.txt",
    "model-skeleton.gguf",
    "ple-fp8.gguf",
    "profile.bin",
    "mtp",
    "tokenizer",
]

TIER_SPECS: dict[str, dict[str, Any]] = {
    "35b": {
        "engine": "native-ggml",
        "disk_gib": 42.0,
        "peak_ram_gib": 3.5,
        "vulkan_vram_gib": 5.5,
        "notes": "Streams experts from SSD into fixed slots (~2.9-3.4 GiB peak RAM on CPU/Metal; ~5.35 GiB GPU on Windows Vulkan).",
    },
    "120b-q3k": {
        "engine": "edge0-strata",
        "model_name": "edge0-120b-q3k",
        **DELEGATED_MODELS["edge0-120b-q3k"],
    },
    "120b-fp4": {
        "engine": "edge0-strata",
        "model_name": "edge0-120b-fp4",
        **DELEGATED_MODELS["edge0-120b-fp4"],
    },
    "145b-q3k": {
        "engine": "edge0-strata",
        "model_name": "edge0-145b-q3k",
        **DELEGATED_MODELS["edge0-145b-q3k"],
    },
    "145b-fp4": {
        "engine": "edge0-strata",
        "model_name": "edge0-145b-fp4",
        **DELEGATED_MODELS["edge0-145b-fp4"],
    },
}


def _http_get_json(url: str, headers: dict[str, str], timeout: float) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=headers, method="GET")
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
        try:
            body = json.loads(raw)
        except json.JSONDecodeError:
            body = raw
        return {"ok": False, "status": exc.code, "error": str(exc.reason), "body": body}
    except Exception as exc:  # noqa: BLE001 - intentional network error boundary
        return {"ok": False, "status": None, "error": str(exc), "body": None}


def cmd_probe_server(args: argparse.Namespace) -> int:
    base_url = args.url.rstrip("/")
    token = args.api_key
    if args.api_key_file:
        key_path = Path(args.api_key_file)
        if not key_path.is_file():
            print(json.dumps({"ok": False, "error": f"API key file not found: {key_path}"}, indent=2))
            return 2
        token = key_path.read_text(encoding="utf-8").strip()
        if not token:
            print(json.dumps({"ok": False, "error": f"API key file is empty: {key_path}"}, indent=2))
            return 2

    headers = {"Accept": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    endpoints = ["/health", "/v1/models"]
    if args.include_status:
        endpoints.append("/status")

    results: dict[str, Any] = {}
    all_ok = True
    for ep in endpoints:
        res = _http_get_json(f"{base_url}{ep}", headers, args.timeout)
        results[ep] = res
        if not res["ok"]:
            all_ok = False

    summary: dict[str, Any] = {
        "ok": all_ok,
        "base_url": base_url,
        "auth_header_sent": bool(token),
        "endpoints": results,
    }
    if not all_ok:
        statuses = {ep: r.get("status") for ep, r in results.items()}
        if 401 in statuses.values():
            summary["hint"] = "Server returned 401. Non-loopback listeners require --api-key or --api-key-file."
        elif all(s is None for s in statuses.values()):
            summary["hint"] = "Unable to connect. Confirm edge0-infer serve is running and listening on this host/port."

    print(json.dumps(summary, indent=2))
    return 0 if all_ok else 1


def _validate_strata_args(data: dict[str, Any], errors: list[str], warnings: list[str]) -> None:
    raw_args = data.get("args", [])
    if not isinstance(raw_args, list):
        errors.append("Field 'args' must be a list of CLI argument strings.")
        return

    arg_tokens = [str(x) for x in raw_args]
    arg_set = set(arg_tokens)

    # Check disallowed flag combinations for dual-GPU peer mode
    if "--peer-device" in arg_set:
        if "--layer-split" in arg_set:
            errors.append("Invalid Strata config: --peer-device cannot be combined with --layer-split.")
        for conflict in ("--expert-cache-device1", "--expert-cache-device2", "--expert-cache-device3"):
            if conflict in arg_set:
                errors.append(f"Invalid Strata config: --peer-device cannot be combined with {conflict}.")
        gpu_cfg = data.get("gpu")
        if not (isinstance(gpu_cfg, list) and len(gpu_cfg) >= 2):
            warnings.append("Dual-GPU --peer-device is set, but 'gpu' is not a 2+ device array (e.g. [0, 1]).")
        env_cfg = data.get("env") or {}
        if str(env_cfg.get("STRATA_LATENT_U_GPU", "1")) == "0":
            errors.append("STRATA_LATENT_U_GPU must remain enabled (1) when --peer-device serves latent experts.")

    # Check residency profile dependency
    if ("--resident-budget-gib" in arg_set or "--resident-experts" in arg_set) and "--expert-profile" not in arg_set:
        errors.append("--resident-budget-gib / --resident-experts requires a static --expert-profile path.")

    # Check vision consistency
    has_vision_obj = isinstance(data.get("vision"), dict)
    has_vision_flag = "--vision" in arg_set
    if has_vision_obj and not has_vision_flag:
        warnings.append("Config defines 'vision' object, but '--vision' is missing from 'args'.")
    if has_vision_flag and not has_vision_obj:
        errors.append("Config includes '--vision' in 'args', but top-level 'vision' object is missing.")
    if has_vision_obj:
        v = data["vision"]
        for req_key in ("exe", "mmproj", "model"):
            if not v.get(req_key):
                errors.append(f"Vision object is missing required field '{req_key}'.")

    # Check HIP/Windows backslash pitfall
    env_cfg = data.get("env") if isinstance(data.get("env"), dict) else {}
    if data.get("backend") == "hip":
        for env_key in ("STRATA_LATENT_FUSED", "STRATA_LATENT_FUSED_DU", "STRATA_LAT_FUSED_Q3K"):
            if str(env_cfg.get(env_key, "0")) != "0":
                warnings.append(f"HIP backend usually requires {env_key}=0 unless running Linux gfx11 matrix-core build.")
        latent_a = str(env_cfg.get("STRATA_LATENT_A", ""))
        if latent_a and "\\" in latent_a and "/" not in latent_a:
            errors.append("HIP backend requires forward slashes '/' in STRATA_LATENT_A so labels.bin resolves cleanly.")


def cmd_check_model_json(args: argparse.Namespace) -> int:
    target = Path(args.path)
    model_dir: Path | None = None
    json_path: Path

    if target.is_dir():
        model_dir = target
        json_path = target / "model.json"
    else:
        json_path = target
        if target.name == "model.json":
            model_dir = target.parent

    if not json_path.is_file():
        print(json.dumps({"ok": False, "error": f"File not found: {json_path}"}, indent=2))
        return 2

    try:
        data = json.loads(json_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        print(json.dumps({"ok": False, "error": f"Invalid JSON in {json_path}: {exc}"}, indent=2))
        return 2

    if not isinstance(data, dict):
        print(json.dumps({"ok": False, "error": "Top-level JSON value must be an object."}, indent=2))
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    checks: dict[str, Any] = {}

    if "format_version" in data:
        kind = "native-engine-manifest"
        checks["format_version"] = data.get("format_version")
        checks["model_id"] = data.get("model_id") or data.get("model_name")
    elif "exe" in data and "args" in data:
        kind = "strata-server-config"
        checks["model_name"] = data.get("model_name")
        checks["exe"] = data.get("exe")
        _validate_strata_args(data, errors, warnings)
    elif "model_name" in data:
        kind = "delegated-model-json"
        mname = str(data["model_name"])
        checks["model_name"] = mname
        spec = DELEGATED_MODELS.get(mname)
        if not spec:
            warnings.append(
                f"Unrecognized delegated model_name '{mname}'. Known v0.3.2 names: {', '.join(DELEGATED_MODELS)}."
            )
        else:
            checks["default_alias"] = spec["alias"]
            checks["expert_format"] = spec["expert_format"]
            checks["weights_gib"] = spec["weights_gib"]
            if model_dir is not None and not args.skip_files:
                missing: list[str] = []
                for rel in DELEGATED_BASE_FILES:
                    if not (model_dir / rel).exists():
                        missing.append(rel)
                if spec["needs_scales"] and not (model_dir / "scales").exists():
                    missing.append("scales/")
                du_choice = args.du or "q8"
                du_file = f"latent_dense_{du_choice}.bin"
                if not (model_dir / du_file).exists():
                    missing.append(du_file)
                checks["checked_directory"] = str(model_dir)
                checks["du_checked"] = du_choice
                checks["missing_files"] = missing
                if missing:
                    errors.append(f"Missing required model folder entries: {', '.join(missing)}")
        if "args" in data or "vision" in data:
            _validate_strata_args(data, errors, warnings)
    else:
        kind = "unknown"
        errors.append("JSON has neither 'format_version' (native), 'model_name' (delegated), nor 'exe'+'args' (Strata config).")

    report = {
        "ok": len(errors) == 0,
        "path": str(json_path),
        "detected_kind": kind,
        "details": checks,
        "warnings": warnings,
        "errors": errors,
    }
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


def cmd_plan_memory(args: argparse.Namespace) -> int:
    spec = TIER_SPECS[args.tier]
    os_name = args.os
    vram = float(args.vram_gb)
    ram = float(args.ram_gb)
    peer_vram = float(args.peer_vram_gb)

    recommendations: list[str] = []
    warnings: list[str] = []
    flags: list[str] = []

    if spec["engine"] == "native-ggml":
        disk_ok_note = f"Requires ~{spec['disk_gib']:.0f} GB disk space for download and conversion."
        if ram < 4.5:
            status = "unlikely-to-fit"
            warnings.append("Host RAM is under 4.5 GiB; native 35B peaks around 2.9-3.4 GiB plus OS overhead.")
        else:
            status = "fits-streaming-ssd"
        if os_name == "macos":
            recommendations.append("Use edge0-infer serve --model <MOE_ASSETS_35B> --device metal")
        elif os_name == "windows" and vram >= 6.0:
            recommendations.append("Use windows-vulkan build with --device vulkan (or --device cpu --prefill-device vulkan)")
        else:
            recommendations.append("Use edge0-infer serve --model <MOE_ASSETS_35B> --device cpu")
        recommendations.append(disk_ok_note)
        result = {
            "tier": args.tier,
            "engine": spec["engine"],
            "os": os_name,
            "input_budget": {"vram_gb": vram, "ram_gb": ram, "peer_vram_gb": peer_vram},
            "verdict": status,
            "notes": spec["notes"],
            "recommended_flags": flags,
            "recommendations": recommendations,
            "warnings": warnings,
        }
        print(json.dumps(result, indent=2))
        return 0

    # Delegated edge0-strata tier (120b / 145b)
    weights_gib = spec["weights_gib"]
    full_vram = spec["full_vram_gib"]
    full_ram = spec["full_ram_gib"]
    constrained = spec["constrained_tested"]

    if os_name == "macos":
        unified_gb = max(ram, vram)
        recommendations.append("Use macOS Metal build (edge0-strata/build-metal/strata); default context is 32768 and ple-io=direct.")
        recommendations.append("Ensure the model folder is writable on first start so mtp-q2_0.gguf can be generated.")
        if unified_gb >= weights_gib + 16.0:
            status = "fits-unified-memory"
        elif unified_gb >= weights_gib * 0.75:
            status = "tight-unified-memory"
            warnings.append("Unified memory is tight; consider --model-option du=q4 and --mmap-experts.")
            flags.extend(["--model-option", "du=q4", "--strata-arg", "--mmap-experts"])
        else:
            status = "insufficient-local-memory"
            warnings.append(
                f"{args.tier} weights are {weights_gib:.2f} GiB; host unified memory ({unified_gb:.1f} GiB) is too small for local serving."
            )
            recommendations.append("Run edge0-infer serve on a higher-memory Apple Silicon or CUDA 13 machine and connect over LAN with --api-key-file.")
    else:
        # Linux or Windows NVIDIA CUDA 13
        if vram <= 0:
            status = "no-supported-gpu"
            warnings.append(f"{args.tier} requires an NVIDIA GPU with CUDA 13 on {os_name} (or Apple Silicon Metal on macOS).")
            recommendations.append("Do not build/run 145B/120B locally without CUDA 13 GPU. Connect as OpenAI/Anthropic client to a remote Edge0 server or use Edge0-35B on CPU.")
        elif peer_vram >= 20.0 and vram >= 20.0:
            status = "fits-dual-gpu"
            recommendations.append(
                "Launch edge0-strata/serve/server.py directly with \"gpu\": [0, 1] and peer flags (edge0-infer --device handles 1 GPU)."
            )
            flags.extend(["--peer-device", "1", "--peer-reserve-mib", "1024", "--peer-slots", "0"])
            if os_name == "windows":
                warnings.append("Dual-GPU peer mode is upstream-documented for Linux NVIDIA; verify PCIe mapped memory behavior on Windows.")
        elif vram >= full_vram and ram >= full_ram:
            status = "fits-full-residency"
            recommendations.append("Full GPU+RAM disjoint residency fits measured upstream profile; default edge0-infer serve settings apply.")
        elif constrained and vram >= constrained[0] and ram >= constrained[1]:
            status = "fits-constrained-ssd-offload"
            ram_cap = max(8, int(ram - 4))
            flags.extend([
                "--strata-arg", "--vram-reserve-mib", "--strata-arg", "1024",
                "--strata-arg", "--resident-budget-gib", "--strata-arg", str(ram_cap),
                "--strata-arg", "--kv-resident", "--strata-arg", "0",
            ])
            recommendations.append(
                "Matches upstream constrained budget test class (16 GiB VRAM + 20 GiB RAM) using SSD offload and disjoint GPU/RAM caches."
            )
            recommendations.append("Ensure fast NVMe SSD storage and keep --expert-profile pointing to profile.bin.")
        else:
            status = "below-measured-budget"
            warnings.append(
                f"Below upstream measured budgets for {args.tier} (weights {weights_gib:.2f} GiB; full residency ~{full_vram:.1f} GiB VRAM + {full_ram:.1f} GiB RAM)."
            )
            if constrained is None:
                warnings.append("Upstream does NOT publish a 16 GiB VRAM + 20 GiB RAM test for 145B NVFP4; prefer 145b-q3k or 120b-q3k on constrained hardware.")
            recommendations.append("Try 120b-q3k (27.98 GiB) or 35b native engine, or connect to a remote GPU host running edge0-infer serve.")

    result = {
        "tier": args.tier,
        "model_name": spec["model_name"],
        "engine": spec["engine"],
        "os": os_name,
        "input_budget": {"vram_gb": vram, "ram_gb": ram, "peer_vram_gb": peer_vram},
        "weights_gib": weights_gib,
        "verdict": status,
        "recommended_flags": flags,
        "recommendations": recommendations,
        "warnings": warnings,
    }
    print(json.dumps(result, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="edge0_client_check.py",
        description="Zero-dependency Edge0 server probe, model.json validator, and VRAM/RAM planner.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_probe = sub.add_parser("probe-server", help="Probe /health, /v1/models, and optional /status on an Edge0 server.")
    p_probe.add_argument("--url", default="http://127.0.0.1:8000", help="Server base URL (default: http://127.0.0.1:8000)")
    p_probe.add_argument("--api-key", default=os.environ.get("EDGE0_API_KEY", ""), help="Bearer token (or set EDGE0_API_KEY)")
    p_probe.add_argument("--api-key-file", default="", help="Path to token file matching edge0-infer --api-key-file")
    p_probe.add_argument("--include-status", action="store_true", help="Also query GET /status")
    p_probe.add_argument("--timeout", type=float, default=5.0, help="HTTP timeout in seconds (default: 5.0)")
    p_probe.set_defaults(func=cmd_probe_server)

    p_check = sub.add_parser("check-model-json", help="Validate an Edge0 model directory, model.json, or Strata server config JSON.")
    p_check.add_argument("path", help="Path to model folder, model.json, or Strata server config JSON")
    p_check.add_argument("--du", choices=("q8", "q4"), default="q8", help="D/U projection format to verify in model folder (default: q8)")
    p_check.add_argument("--skip-files", action="store_true", help="Validate JSON schema only without checking sibling weight files")
    p_check.set_defaults(func=cmd_check_model_json)

    p_plan = sub.add_parser("plan-memory", help="Estimate VRAM/RAM residency fit and print recommended launch flags.")
    p_plan.add_argument("--tier", choices=tuple(TIER_SPECS.keys()), required=True, help="Edge0 model tier")
    p_plan.add_argument("--vram-gb", type=float, default=0.0, help="Primary GPU VRAM in GiB (0 for CPU-only)")
    p_plan.add_argument("--ram-gb", type=float, required=True, help="Host system RAM (or Apple unified memory) in GiB")
    p_plan.add_argument("--peer-vram-gb", type=float, default=0.0, help="Optional second NVIDIA GPU VRAM in GiB")
    p_plan.add_argument("--os", choices=("linux", "windows", "macos"), default="linux", help="Target host OS")
    p_plan.set_defaults(func=cmd_plan_memory)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
