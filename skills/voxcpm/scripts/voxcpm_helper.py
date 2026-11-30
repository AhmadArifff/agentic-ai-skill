#!/usr/bin/env python3
"""
voxcpm_helper.py - Zero-dependency Python stdlib helper for the OpenBMB/VoxCPM2 skill.

Commands:
  preflight      Check Python 3.10-3.12 compatibility, uv, GPU/CUDA, FFmpeg/FFprobe,
                 voxcpm CLI, llama.cpp-omni CLI, and recommend the best runtime backend
  format-prompt  Validate VoxCPM2 mode rules (design / clone / ultimate), language support,
                 and emit ready-to-run CLI, Python API, and vLLM-Omni curl snippets
  check-ref      Audit a reference audio clip via ffprobe before cloning (>=16kHz, 3-15s)
  prepare-batch  Split long narration text into clean sentence-bounded lines for `voxcpm batch`
  probe-server   Check reachability of a vLLM-Omni (:8000) or Gradio Web Demo (:8808) server
"""

import argparse
import json
import platform
import re
import shlex
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path

SUPPORTED_LANGUAGES = {
    "ar": "Arabic",
    "my": "Burmese",
    "zh": "Chinese",
    "da": "Danish",
    "nl": "Dutch",
    "en": "English",
    "fi": "Finnish",
    "fr": "French",
    "de": "German",
    "el": "Greek",
    "he": "Hebrew",
    "hi": "Hindi",
    "id": "Indonesian",
    "it": "Italian",
    "ja": "Japanese",
    "km": "Khmer",
    "ko": "Korean",
    "lo": "Lao",
    "ms": "Malay",
    "no": "Norwegian",
    "pl": "Polish",
    "pt": "Portuguese",
    "ru": "Russian",
    "es": "Spanish",
    "sw": "Swahili",
    "sv": "Swedish",
    "tl": "Tagalog",
    "th": "Thai",
    "tr": "Turkish",
    "vi": "Vietnamese",
}

SENT_SPLIT_RE = re.compile(r"(?<=[.!?。！？])\s+")


def run_cmd(cmd: list[str], timeout: int = 6) -> tuple[int, str]:
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, check=False)
        out = (p.stdout or p.stderr or "").strip()
        return p.returncode, out
    except Exception as exc:
        return 1, str(exc)


def find_compatible_pythons() -> list[str]:
    found = []
    cur_ver = sys.version_info[:2]
    if (3, 10) <= cur_ver < (3, 13):
        found.append(f"{cur_ver[0]}.{cur_ver[1]} ({sys.executable})")
    if shutil.which("py"):
        rc, out = run_cmd(["py", "-0p"])
        if rc == 0:
            for line in out.splitlines():
                m = re.search(r"3\.(10|11|12)\b", line)
                if m:
                    entry = line.strip()
                    if entry not in found:
                        found.append(entry)
    for cand in ("python3.12", "python3.11", "python3.10"):
        p = shutil.which(cand)
        if p and p not in " ".join(found):
            found.append(f"{cand} ({p})")
    return found


def cmd_preflight(args: argparse.Namespace) -> int:
    sys_name = platform.system()
    cur_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    cur_compat = (3, 10) <= sys.version_info[:2] < (3, 13)
    compat_pythons = find_compatible_pythons()
    uv_bin = shutil.which("uv")
    voxcpm_bin = shutil.which("voxcpm")
    gguf_bin = shutil.which("voxcpm2-cli")
    ffmpeg_bin = shutil.which("ffmpeg")
    ffprobe_bin = shutil.which("ffprobe")
    nvsmi_bin = shutil.which("nvidia-smi")

    gpu_info = None
    gpu_vram_mb = None
    if nvsmi_bin:
        rc, out = run_cmd([nvsmi_bin, "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"])
        if rc == 0 and out:
            gpu_info = out.splitlines()[0].strip()
            m_mb = re.search(r"(\d+)\s*MiB", gpu_info, re.IGNORECASE)
            if m_mb:
                gpu_vram_mb = int(m_mb.group(1))

    if gpu_vram_mb and gpu_vram_mb >= 7500:
        recommended = "local_pytorch_cuda"
        rec_reason = f"NVIDIA GPU detected ({gpu_info}, >=8 GB VRAM): run `voxcpm` PyTorch/CUDA or Nano-vLLM / vLLM-Omni."
    elif sys_name == "Darwin" and platform.machine().lower() in ("arm64", "aarch64"):
        recommended = "apple_metal_or_gguf"
        rec_reason = "Apple Silicon detected: run `voxcpm` with `--device mps` or `llama.cpp-omni` GGUF Q8_0 (Metal)."
    else:
        recommended = "remote_vllm_omni_or_gguf_cpu"
        rec_reason = (
            "No NVIDIA CUDA GPU detected on this machine. For VoxCPM2 (2B), use a remote GPU `vLLM-Omni` "
            "(`/v1/audio/speech`), local `llama.cpp-omni` GGUF Q8_0 (`voxcpm2-cli`), or `audio8-tts` 0.1B ONNX for fast local CPU."
        )

    install_hint = (
        "uv venv .venv-voxcpm --python 3.12 && .venv-voxcpm\\Scripts\\activate && uv pip install voxcpm"
        if sys_name == "Windows" and uv_bin
        else "Create a Python 3.10-3.12 venv and run: pip install voxcpm"
    )

    payload = {
        "os": sys_name,
        "default_python": cur_ver,
        "default_python_compatible_310_312": cur_compat,
        "compatible_pythons_detected": compat_pythons,
        "uv_available": bool(uv_bin),
        "gpu_nvidia": gpu_info,
        "gpu_vram_mib": gpu_vram_mb,
        "tools": {
            "voxcpm_cli": voxcpm_bin,
            "voxcpm2_gguf_cli": gguf_bin,
            "ffmpeg": ffmpeg_bin,
            "ffprobe": ffprobe_bin,
        },
        "recommended_backend": recommended,
        "recommendation": rec_reason,
        "python_venv_install_hint": install_hint,
    }

    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"VoxCPM2 Preflight ({sys_name}, default Python {cur_ver})")
        print(f"  Python 3.10-3.12 : {'OK (default)' if cur_compat else 'DEFAULT UNSUPPORTED (use 3.10-3.12 venv)'}")
        if compat_pythons:
            print(f"  Compatible found : {'; '.join(compat_pythons)}")
        print(f"  uv               : {uv_bin or 'not found'}")
        print(f"  NVIDIA GPU       : {gpu_info or 'NOT FOUND (no CUDA GPU)'}")
        print(f"  ffmpeg / ffprobe : {'OK' if (ffmpeg_bin and ffprobe_bin) else 'MISSING'}")
        print(f"  voxcpm CLI       : {voxcpm_bin or 'not installed'}")
        print(f"  voxcpm2-cli GGUF : {gguf_bin or 'not installed'}")
        print(f"  Recommended      : {recommended}")
        print(f"  Advice           : {rec_reason}")
        if not voxcpm_bin:
            print(f"  Install Hint     : {install_hint}")
    return 0


def cmd_format_prompt(args: argparse.Namespace) -> int:
    errors = []
    warnings = []

    text = args.text.strip()
    control = (args.control or "").strip()
    if not text:
        errors.append("--text must not be empty.")

    lang = (args.lang or "").strip().lower()
    if lang and lang != "auto" and lang not in SUPPORTED_LANGUAGES:
        warnings.append(
            f"Language code '{lang}' is not in VoxCPM2's 30 officially listed languages; test output carefully or fine-tune."
        )

    if not (0.1 <= args.cfg <= 10.0):
        errors.append("--cfg must be between 0.1 and 10.0 (recommended 1.0 - 3.0).")
    if not (1 <= args.timesteps <= 100):
        errors.append("--timesteps must be between 1 and 100 (recommended 4 - 30).")

    mode = args.mode
    if mode == "design":
        if args.ref or args.prompt_text:
            errors.append("mode 'design' does not accept --ref or --prompt-text; use 'clone' or 'ultimate'.")
    elif mode == "clone":
        if not args.ref:
            errors.append("mode 'clone' (Controllable Cloning) requires --ref <audio.wav>.")
        if args.prompt_text:
            errors.append("mode 'clone' does not use --prompt-text; use mode 'ultimate' (without --control).")
    elif mode == "ultimate":
        if not args.ref or not args.prompt_text:
            errors.append("mode 'ultimate' requires BOTH --ref <audio.wav> and --prompt-text <exact transcript>.")
        if control:
            errors.append("Upstream VoxCPM2 rule: --control CANNOT be used together with --prompt-text in Ultimate Cloning.")

    if errors:
        payload = {"valid": False, "errors": errors, "warnings": warnings}
        if args.json:
            print(json.dumps(payload, indent=2, ensure_ascii=False))
        else:
            for e in errors:
                print(f"[ERROR] {e}", file=sys.stderr)
        return 1

    final_text = f"({control}){text}" if control else text

    if mode == "design":
        cli_parts = ["voxcpm", "design", "--text", text]
        if control:
            cli_parts += ["--control", control]
    elif mode == "clone":
        cli_parts = ["voxcpm", "clone", "--text", text, "--reference-audio", args.ref]
        if control:
            cli_parts += ["--control", control]
    else:
        cli_parts = [
            "voxcpm", "clone",
            "--text", text,
            "--prompt-audio", args.ref,
            "--prompt-text", args.prompt_text,
            "--reference-audio", args.ref,
        ]
    cli_parts += [
        "--cfg-value", str(args.cfg),
        "--inference-timesteps", str(args.timesteps),
        "--seed", str(args.seed),
        "--output", args.output,
    ]
    if args.timestamps:
        cli_parts += ["--timestamps", "--timestamp-level", "word"]
        if lang:
            cli_parts += ["--timestamp-language", lang]

    cli_str = " ".join(shlex.quote(p) for p in cli_parts)

    py_args = [f'text={json.dumps(final_text, ensure_ascii=False)}']
    if mode == "clone":
        py_args.append(f'reference_wav_path={json.dumps(args.ref)}')
    elif mode == "ultimate":
        py_args.append(f'prompt_wav_path={json.dumps(args.ref)}')
        py_args.append(f'prompt_text={json.dumps(args.prompt_text, ensure_ascii=False)}')
        py_args.append(f'reference_wav_path={json.dumps(args.ref)}')
    py_args += [f"cfg_value={args.cfg}", f"inference_timesteps={args.timesteps}", f"seed={args.seed}"]
    py_snippet = f"wav = model.generate({', '.join(py_args)})"

    vllm_payload = {"model": "openbmb/VoxCPM2", "input": final_text, "voice": "default"}

    result = {
        "valid": True,
        "mode": mode,
        "language": SUPPORTED_LANGUAGES.get(lang, lang or "auto"),
        "final_text": final_text,
        "warnings": warnings,
        "cli_command": cli_str,
        "python_call": py_snippet,
        "vllm_omni_body": vllm_payload,
    }
    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"Mode     : {mode} | Language: {result['language']}")
        print(f"Text     : {final_text}")
        print(f"CLI      : {cli_str}")
        print(f"Python   : {py_snippet}")
        for w in warnings:
            print(f"[WARN] {w}")
    return 0


def cmd_check_ref(args: argparse.Namespace) -> int:
    ffprobe = shutil.which("ffprobe")
    if not ffprobe:
        print("ERROR: ffprobe not found on PATH.", file=sys.stderr)
        return 1
    audio_path = Path(args.audio).resolve()
    if not audio_path.exists():
        print(f"ERROR: Audio file not found: {audio_path}", file=sys.stderr)
        return 1

    rc, out = run_cmd(
        [ffprobe, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(audio_path)],
        timeout=15,
    )
    if rc != 0:
        print(f"ERROR: ffprobe failed: {out}", file=sys.stderr)
        return 1

    data = json.loads(out)
    fmt = data.get("format", {})
    a_stream = next((s for s in data.get("streams", []) if s.get("codec_type") == "audio"), None)
    if not a_stream:
        print("ERROR: No audio stream found in file.", file=sys.stderr)
        return 1

    dur = round(float(fmt.get("duration", a_stream.get("duration", 0.0))), 3)
    sr = int(a_stream.get("sample_rate", 0))
    ch = int(a_stream.get("channels", 0))
    codec = a_stream.get("codec_name", "unknown")

    checks = []
    ok = True
    if sr < 16000:
        ok = False
        checks.append(f"FAIL: sample rate {sr}Hz < 16000Hz (VoxCPM2 AudioVAE encoder expects >=16kHz)")
    else:
        checks.append(f"PASS: sample rate {sr}Hz (>=16kHz encoder requirement)")

    if dur < 2.0:
        ok = False
        checks.append(f"FAIL: duration {dur}s is too short (<2s); provide 3-15s of clean speech")
    elif dur > 25.0:
        checks.append(f"WARN: duration {dur}s is long (>25s); trim to a clean 5-15s segment for fastest cloning")
    else:
        checks.append(f"PASS: duration {dur}s (ideal cloning window)")

    if ch > 1:
        checks.append(f"NOTE: {ch} channels detected; downmixing to 16kHz mono PCM WAV is recommended for cleanest reference input")
    else:
        checks.append("PASS: mono channel")

    norm_cmd = (
        f'ffmpeg -y -i "{audio_path}" -ac 1 -ar 16000 -c:a pcm_s16le '
        f'"{audio_path.with_stem(audio_path.stem + "_16k_mono").with_suffix(".wav")}"'
    )
    payload = {
        "file": str(audio_path),
        "ready": ok,
        "codec": codec,
        "sample_rate": sr,
        "channels": ch,
        "duration_sec": dur,
        "checks": checks,
        "normalize_command": norm_cmd,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"Reference Audio Audit: {'READY' if ok else 'NEEDS FIX'} ({audio_path.name})")
        print(f"  Format: {codec} | {sr}Hz | ch={ch} | {dur}s")
        for c in checks:
            print(f"  - {c}")
        print(f"  Clean 16kHz mono WAV cmd: {norm_cmd}")
    return 0 if ok else 1


def split_into_chunks(text: str, max_chars: int) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return []
    sentences = [s.strip() for s in SENT_SPLIT_RE.split(cleaned) if s.strip()]
    chunks = []
    buf = ""
    for sent in sentences:
        if len(sent) > max_chars:
            if buf:
                chunks.append(buf)
                buf = ""
            # Split overly long sentence on commas/spaces cleanly
            words = sent.split(" ")
            part = ""
            for w in words:
                cand = (part + " " + w).strip()
                if part and len(cand) > max_chars:
                    chunks.append(part)
                    part = w
                else:
                    part = cand
            if part:
                chunks.append(part)
            continue
        cand = (buf + " " + sent).strip() if buf else sent
        if buf and len(cand) > max_chars:
            chunks.append(buf)
            buf = sent
        else:
            buf = cand
    if buf:
        chunks.append(buf)
    return chunks


def cmd_prepare_batch(args: argparse.Namespace) -> int:
    src = Path(args.input).resolve()
    if not src.exists():
        print(f"ERROR: Input script not found: {src}", file=sys.stderr)
        return 1
    raw = src.read_text(encoding="utf-8-sig", errors="replace")
    chunks = split_into_chunks(raw, args.max_chars)
    control = (args.control or "").strip()
    lines = [f"({control}){c}" if control else c for c in chunks]

    out_path = Path(args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")

    payload = {
        "input": str(src),
        "output": str(out_path),
        "line_count": len(lines),
        "max_chars": args.max_chars,
        "max_line_len": max((len(l) for l in lines), default=0),
        "batch_cli": f'voxcpm batch --input "{out_path}" --output-dir outs --seed 42',
        "preview": lines[:3],
    }
    if args.json:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        print(f"Wrote {len(lines)} batch line(s) to {out_path} (max len {payload['max_line_len']} chars)")
        print(f"Next: {payload['batch_cli']}")
    return 0


def cmd_probe_server(args: argparse.Namespace) -> int:
    base = args.url.rstrip("/")
    endpoints = [f"{base}/health", f"{base}/v1/models", f"{base}/"]
    results = {}
    reachable = False
    for ep in endpoints:
        req = urllib.request.Request(ep, headers={"User-Agent": "voxcpm-helper/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=args.timeout) as resp:
                body = resp.read(512).decode("utf-8", errors="replace")
                results[ep] = {"status": resp.status, "ok": True, "snippet": body[:160]}
                reachable = True
        except urllib.error.HTTPError as exc:
            results[ep] = {"status": exc.code, "ok": exc.code < 500}
            if exc.code < 500:
                reachable = True
        except Exception as exc:
            results[ep] = {"status": None, "ok": False, "error": str(exc)}

    payload = {"base_url": base, "reachable": reachable, "endpoints": results}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        print(f"VoxCPM Server Probe ({base}): {'REACHABLE' if reachable else 'UNREACHABLE'}")
        for ep, info in results.items():
            print(f"  {ep} -> status={info.get('status')} ok={info.get('ok')}")
    return 0 if reachable else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Zero-dependency helper CLI for OpenBMB/VoxCPM2.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_pre = sub.add_parser("preflight", help="Check Python 3.10-3.12, GPU, FFmpeg, and recommend VoxCPM2 backend")
    p_pre.add_argument("--json", action="store_true")

    p_fmt = sub.add_parser("format-prompt", help="Validate VoxCPM2 mode/flags and emit CLI & Python snippets")
    p_fmt.add_argument("--mode", choices=["design", "clone", "ultimate"], default="design")
    p_fmt.add_argument("--text", required=True, help="Target text to synthesize")
    p_fmt.add_argument("--control", default="", help="Optional natural-language voice/style description")
    p_fmt.add_argument("--lang", default="auto", help="ISO language code (e.g. id, en, ms, zh, ja)")
    p_fmt.add_argument("--ref", default="", help="Reference WAV path (required for clone & ultimate)")
    p_fmt.add_argument("--prompt-text", default="", help="Exact transcript of --ref (required for ultimate)")
    p_fmt.add_argument("--cfg", type=float, default=2.0, help="CFG guidance scale (0.1 - 10.0, default 2.0)")
    p_fmt.add_argument("--timesteps", type=int, default=10, help="Inference timesteps (1 - 100, default 10)")
    p_fmt.add_argument("--seed", type=int, default=42)
    p_fmt.add_argument("--output", default="out.wav")
    p_fmt.add_argument("--timestamps", action="store_true")
    p_fmt.add_argument("--json", action="store_true")

    p_ref = sub.add_parser("check-ref", help="Audit a reference WAV clip via ffprobe before cloning")
    p_ref.add_argument("audio", help="Path to reference audio file")
    p_ref.add_argument("--json", action="store_true")

    p_bat = sub.add_parser("prepare-batch", help="Chunk a long narration script for `voxcpm batch`")
    p_bat.add_argument("input", help="Source narration text file")
    p_bat.add_argument("-o", "--output", required=True, help="Output line-per-utterance batch file")
    p_bat.add_argument("--max-chars", type=int, default=260)
    p_bat.add_argument("--control", default="", help="Optional Voice Design/style control prepended to each line")
    p_bat.add_argument("--json", action="store_true")

    p_srv = sub.add_parser("probe-server", help="Probe a vLLM-Omni (:8000) or Gradio (:8808) endpoint")
    p_srv.add_argument("--url", default="http://127.0.0.1:8000")
    p_srv.add_argument("--timeout", type=int, default=4)
    p_srv.add_argument("--json", action="store_true")

    args = parser.parse_args()
    return {
        "preflight": cmd_preflight,
        "format-prompt": cmd_format_prompt,
        "check-ref": cmd_check_ref,
        "prepare-batch": cmd_prepare_batch,
        "probe-server": cmd_probe_server,
    }[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
