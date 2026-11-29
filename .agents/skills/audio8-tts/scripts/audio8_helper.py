#!/usr/bin/env python3
"""
Audio8 TTS local helper CLI (zero third-party dependencies, Python 3 stdlib + optional ffprobe).

Subcommands:
  chunk-text             Split long scripts into <=150-char chunks (upstream quality limit) and optional batch JSONL.
  check-reference-audio  Inspect a candidate reference WAV/audio clip via wave/ffprobe for voice cloning readiness.
  select-runtime         Recommend the right Audio8 model, runtime path, and license guardrail for language/host/revenue.
  probe-server           Probe a running Audio8 HTTP server (0.1B ONNX :8024, SGLang Omni :8010, or llama-server :8080).
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any


CORE_11_LANGS = {
    "yue", "cantonese", "zh", "chinese", "nl", "dutch", "en", "english",
    "fr", "french", "de", "german", "it", "italian", "ja", "japanese",
    "ko", "korean", "pl", "polish", "es", "spanish",
}

ADDED_12_LANGS = {
    "ar", "arabic", "fi", "finnish", "hi", "hindi", "id", "indonesian",
    "ms", "malay", "no", "nb", "nn", "norwegian", "pt", "portuguese",
    "ru", "russian", "sv", "swedish", "th", "thai", "tr", "turkish",
    "vi", "vietnamese",
}

ZERO1B_PRIMARY_LANGS = {"zh", "chinese", "en", "english"}


def _split_into_chunks(text: str, max_chars: int) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text.strip())
    if not cleaned:
        return []
    if len(cleaned) <= max_chars:
        return [cleaned]

    # Split primarily on sentence terminators (Latin + CJK)
    sentences = [s.strip() for s in re.split(r"(?<=[.!?。！？])\s+", cleaned) if s.strip()]
    chunks: list[str] = []
    current = ""

    def flush(buf: str) -> None:
        if buf.strip():
            chunks.append(buf.strip())

    for sent in sentences:
        if len(sent) <= max_chars:
            candidate = f"{current} {sent}".strip() if current else sent
            if len(candidate) <= max_chars:
                current = candidate
            else:
                flush(current)
                current = sent
            continue

        # Sentence itself exceeds max_chars -> split by clause punctuation, then words/chars
        flush(current)
        current = ""
        clauses = [c.strip() for c in re.split(r"(?<=[,;:，；：])\s*", sent) if c.strip()]
        for clause in clauses:
            if len(clause) <= max_chars:
                candidate = f"{current} {clause}".strip() if current else clause
                if len(candidate) <= max_chars:
                    current = candidate
                else:
                    flush(current)
                    current = clause
            else:
                flush(current)
                current = ""
                words = clause.split(" ")
                if len(words) == 1:
                    # Unspaced script (e.g., CJK/Thai): hard slice cleanly
                    for i in range(0, len(clause), max_chars):
                        flush(clause[i : i + max_chars])
                else:
                    for w in words:
                        if len(w) > max_chars:
                            flush(current)
                            current = ""
                            for i in range(0, len(w), max_chars):
                                flush(w[i : i + max_chars])
                        else:
                            cand = f"{current} {w}".strip() if current else w
                            if len(cand) <= max_chars:
                                current = cand
                            else:
                                flush(current)
                                current = w
    flush(current)
    return chunks


def cmd_chunk_text(args: argparse.Namespace) -> int:
    if args.file:
        src = Path(args.file)
        if not src.is_file():
            print(json.dumps({"ok": False, "error": f"Input file not found: {src}"}, indent=2))
            return 2
        text = src.read_text(encoding="utf-8", errors="replace")
    elif args.text:
        text = args.text
    else:
        print(json.dumps({"ok": False, "error": "Provide --text or --file."}, indent=2))
        return 2

    if args.max_chars < 20:
        print(json.dumps({"ok": False, "error": "--max-chars must be at least 20."}, indent=2))
        return 2

    chunks = _split_into_chunks(text, args.max_chars)
    records: list[dict[str, Any]] = []
    for idx, ch in enumerate(chunks, start=1):
        rec: dict[str, Any] = {"id": f"{args.prefix}_{idx:03d}", "text": ch}
        if args.reference_audio:
            rec["reference_audio"] = args.reference_audio
            rec["reference_text"] = args.reference_text or ""
        records.append(rec)

    written = None
    if args.out_jsonl:
        out_path = Path(args.out_jsonl)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text("\n".join(json.dumps(r, ensure_ascii=False) for r in records) + "\n", encoding="utf-8")
        written = str(out_path)

    warnings: list[str] = []
    if args.reference_audio and not (args.reference_text and args.reference_text.strip()):
        warnings.append("--reference-audio provided without --reference-text; Audio8 voice cloning requires exact transcript text.")

    report = {
        "ok": len(records) > 0,
        "max_chars": args.max_chars,
        "chunk_count": len(records),
        "max_chunk_len": max((len(r["text"]) for r in records), default=0),
        "written_jsonl": written,
        "chunks": records,
        "warnings": warnings,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if records else 1


def _probe_audio_file(path: Path) -> dict[str, Any]:
    ffprobe = shutil.which("ffprobe")
    if ffprobe:
        cmd = [
            ffprobe, "-v", "error", "-select_streams", "a:0",
            "-show_entries", "stream=codec_name,sample_rate,channels,duration:format=duration,format_name,size",
            "-of", "json", str(path),
        ]
        p = subprocess.run(cmd, capture_output=True, text=True)
        if p.returncode == 0 and p.stdout.strip():
            data = json.loads(p.stdout)
            streams = data.get("streams") or []
            fmt = data.get("format") or {}
            st = streams[0] if streams else {}
            dur_raw = st.get("duration") or fmt.get("duration")
            return {
                "method": "ffprobe",
                "has_audio_stream": bool(streams),
                "codec": st.get("codec_name"),
                "sample_rate": int(st["sample_rate"]) if st.get("sample_rate") else None,
                "channels": int(st["channels"]) if st.get("channels") else None,
                "duration_seconds": round(float(dur_raw), 3) if dur_raw else None,
                "size_bytes": path.stat().st_size,
            }

    # Stdlib wave fallback for PCM WAV files
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        nframes = wf.getnframes()
        return {
            "method": "stdlib-wave",
            "has_audio_stream": True,
            "codec": f"pcm_{wf.getsampwidth() * 8}",
            "sample_rate": sr,
            "channels": wf.getnchannels(),
            "duration_seconds": round(nframes / sr, 3) if sr else None,
            "size_bytes": path.stat().st_size,
        }


def cmd_check_reference_audio(args: argparse.Namespace) -> int:
    target = Path(args.path)
    if not target.is_file():
        print(json.dumps({"ok": False, "error": f"Audio file not found: {target}"}, indent=2))
        return 2

    errors: list[str] = []
    warnings: list[str] = []
    try:
        info = _probe_audio_file(target)
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"ok": False, "error": f"Unable to inspect audio file: {exc}"}, indent=2))
        return 1

    if not info.get("has_audio_stream"):
        errors.append("File contains no readable audio stream.")
    dur = info.get("duration_seconds")
    if dur is not None:
        if dur < 1.5:
            warnings.append(f"Reference clip is very short ({dur}s); 3-15 seconds of clean speech works best for zero-shot cloning.")
        elif dur > 30.0:
            warnings.append(f"Reference clip is long ({dur}s); trim to a clean 5-15 second excerpt for lower latency and better stability.")
    sr = info.get("sample_rate")
    if sr is not None and sr < 16000:
        warnings.append(f"Low sample rate ({sr} Hz); prefer >= 24 kHz or 44.1 kHz clean WAV.")
    if target.suffix.lower() != ".wav":
        warnings.append(f"Input is '{target.suffix}'; Audio8 CLI/llama.cpp examples expect clean WAV input (convert via ffmpeg-skill if needed).")
    if args.reference_text is not None:
        if not args.reference_text.strip():
            errors.append("--reference-text is empty; provide the exact spoken transcript of the reference clip.")
    else:
        warnings.append("No --reference-text supplied yet; remember to pass the exact spoken transcript at synthesis time.")

    report = {
        "ok": len(errors) == 0,
        "path": str(target),
        "audio": info,
        "warnings": warnings,
        "errors": errors,
        "consent_reminder": "Only clone voices you own or have explicit speaker consent to synthesize.",
    }
    print(json.dumps(report, indent=2))
    return 0 if not errors else 1


def cmd_select_runtime(args: argparse.Namespace) -> int:
    lang = args.lang.strip().lower()
    os_name = args.os
    has_cuda = bool(args.has_cuda)
    ram_gb = float(args.ram_gb)
    rev = args.annual_revenue_usd

    warnings: list[str] = []
    notes: list[str] = []

    in_core11 = lang in CORE_11_LANGS
    in_added12 = lang in ADDED_12_LANGS
    in_01b = lang in ZERO1B_PRIMARY_LANGS

    if not (in_core11 or in_added12):
        warnings.append(f"Language '{args.lang}' is outside the 23 documented Realistic Air languages; quality is not guaranteed.")

    if in_added12 or not in_01b or (rev is not None and rev >= 2_000_000):
        model_id = "Edge0/Audio8-TTS-Realistic-Air"
        license_name = "Apache-2.0"
        if in_added12:
            notes.append(f"Language '{args.lang}' requires Realistic Air 0.6B (added in the 23-language release).")
        if rev is not None and rev >= 2_000_000:
            notes.append("Annual revenue >= US$2M: Realistic Air 0.6B (Apache-2.0) avoids Audio8 Community License v1.0 commercial threshold on 0.1B.")
        notes.append("Realistic Air has NO ONNX export.")

        if has_cuda and os_name == "linux":
            runtime = "sglang-omni-or-transformers-cuda"
            notes.append("Use SGLang Omni (:8010) for multi-request OpenAI /v1/audio/speech serving, or audio8_tts_infer.py for single/batch jobs.")
        elif has_cuda and os_name == "windows":
            runtime = "transformers-cuda-cli"
            notes.append("Run audio8_tts_infer.py on CUDA GPU (pin transformers >=4.57.0,<5).")
        elif os_name in ("linux", "macos") and ram_gb >= 6.0:
            runtime = "llama-cpp-gguf-cpu"
            notes.append("Use native llama.cpp GGUF F32 bundle (3.76 GB) with --gpu-layers 0 on CPU (macOS Metal is experimental).")
        else:
            runtime = "remote-gpu-or-linux-llama-cpp-server"
            warnings.append(
                f"Host ({os_name}, CUDA={has_cuda}, RAM={ram_gb} GB) is not ideal for local 0.6B Realistic Air "
                "(Windows llama.cpp build is untested upstream and Realistic Air has no ONNX export)."
            )
            notes.append("Run Realistic Air on a remote Linux CUDA / SGLang Omni (:8010) or Linux llama-server (:8080) and call /v1/audio/speech over HTTP.")
    else:
        # CN/EN + revenue < $2M (or unspecified)
        if has_cuda:
            model_id = "Edge0/Audio8-TTS-Realistic-Air"
            license_name = "Apache-2.0"
            runtime = "sglang-omni-or-transformers-cuda"
            notes.append("CUDA GPU available: Realistic Air 0.6B (Apache-2.0) gives higher realism than 0.1B.")
        else:
            model_id = "Edge0/Audio8-TTS-Preview-0.1b (ONNX: Edge0/audio8-TTS-0.1B-ONNX-INT8)"
            license_name = "Audio8 Community License v1.0 (royalty-free < US$2M annual revenue)"
            runtime = "onnx-0.1b-int8-cpu"
            notes.append("CPU-only EN/ZH host: use onnx_runtime_0_1b_int8/ (Windows setup.ps1/start_server.ps1 or Linux setup.sh on :8024).")
            if rev is None:
                warnings.append("Verify entity annual revenue (incl. parent/affiliates) is below US$2,000,000 before commercial use of 0.1B.")

    report = {
        "ok": True,
        "inputs": {"lang": args.lang, "os": os_name, "has_cuda": has_cuda, "ram_gb": ram_gb, "annual_revenue_usd": rev},
        "recommended_model": model_id,
        "recommended_runtime": runtime,
        "license": license_name,
        "notes": notes,
        "warnings": warnings,
    }
    print(json.dumps(report, indent=2))
    return 0


def _http_get(url: str, timeout: float) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"Accept": "application/json"}, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            try:
                body: Any = json.loads(raw)
            except json.JSONDecodeError:
                body = raw[:400]
            return {"ok": True, "status": resp.status, "body": body}
    except urllib.error.HTTPError as exc:
        return {"ok": False, "status": exc.code, "error": str(exc.reason)}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "status": None, "error": str(exc)}


def cmd_probe_server(args: argparse.Namespace) -> int:
    base = args.url.rstrip("/")
    mode = args.mode
    if mode == "onnx":
        eps = ["/api/health", "/api/voices"]
    elif mode == "sglang":
        eps = ["/health", "/v1/models"]
    elif mode == "llama":
        eps = ["/health"]
    else:
        eps = ["/api/health", "/health", "/v1/models"]

    results = {ep: _http_get(f"{base}{ep}", args.timeout) for ep in eps}
    any_ok = any(r["ok"] for r in results.values())
    all_ok = all(r["ok"] for r in results.values()) if mode != "auto" else any_ok

    detected = None
    if results.get("/api/health", {}).get("ok"):
        detected = "onnx-cpu-server (:8024 style)"
    elif results.get("/v1/models", {}).get("ok"):
        detected = "sglang-omni-openai-server (:8010 style)"
    elif results.get("/health", {}).get("ok"):
        detected = "llama-server-or-generic-tts (:8080 style)"

    report = {
        "ok": all_ok,
        "base_url": base,
        "mode": mode,
        "detected_server": detected,
        "endpoints": results,
    }
    print(json.dumps(report, indent=2))
    return 0 if all_ok else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="audio8_helper.py",
        description="Zero-dependency Audio8 TTS script chunker, reference-audio checker, runtime selector, and server probe.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ch = sub.add_parser("chunk-text", help="Split long text into <=150-char chunks and optional batch JSONL.")
    p_ch.add_argument("--text", default="", help="Inline script text")
    p_ch.add_argument("--file", default="", help="Path to UTF-8 text file")
    p_ch.add_argument("--max-chars", type=int, default=150, help="Max characters per chunk (default: 150)")
    p_ch.add_argument("--prefix", default="seg", help="ID prefix for JSONL rows (default: seg)")
    p_ch.add_argument("--reference-audio", default="", help="Optional reference_audio path to attach to each row")
    p_ch.add_argument("--reference-text", default="", help="Optional reference_text transcript to attach")
    p_ch.add_argument("--out-jsonl", default="", help="Optional output path for batch prompts.jsonl")
    p_ch.set_defaults(func=cmd_chunk_text)

    p_ref = sub.add_parser("check-reference-audio", help="Inspect reference WAV/audio clip for voice cloning readiness.")
    p_ref.add_argument("path", help="Path to reference audio file")
    p_ref.add_argument("--reference-text", default=None, help="Exact spoken transcript to validate alongside audio")
    p_ref.set_defaults(func=cmd_check_reference_audio)

    p_sel = sub.add_parser("select-runtime", help="Recommend Audio8 model, runtime path, and license check.")
    p_sel.add_argument("--lang", required=True, help="Target language code or name (e.g. id, ms, en, zh, ja)")
    p_sel.add_argument("--os", choices=("linux", "windows", "macos"), default="windows", help="Target OS")
    p_sel.add_argument("--has-cuda", action="store_true", help="Set if host has a supported NVIDIA CUDA GPU")
    p_sel.add_argument("--ram-gb", type=float, default=8.0, help="Host system RAM in GiB")
    p_sel.add_argument("--annual-revenue-usd", type=float, default=None, help="Optional entity annual revenue in USD for 0.1B license check")
    p_sel.set_defaults(func=cmd_select_runtime)

    p_pr = sub.add_parser("probe-server", help="Probe a running Audio8 HTTP server.")
    p_pr.add_argument("--url", default="http://127.0.0.1:8024", help="Server base URL (default: http://127.0.0.1:8024)")
    p_pr.add_argument("--mode", choices=("auto", "onnx", "sglang", "llama"), default="auto", help="Server flavor (default: auto)")
    p_pr.add_argument("--timeout", type=float, default=5.0, help="HTTP timeout in seconds (default: 5.0)")
    p_pr.set_defaults(func=cmd_probe_server)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
