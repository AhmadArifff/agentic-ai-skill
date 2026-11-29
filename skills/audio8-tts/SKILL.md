---
name: audio8-tts
description: >-
  Compact zero-shot voice-cloning text-to-speech models and runtimes from
  Edge0-AI (Edge0-AI/Audio8_TTS: 0.6B Realistic Air in 23 languages including
  Indonesian and Malay under Apache-2.0, 0.6B Preview ONNX INT4 under
  Apache-2.0, and 0.1B Falcon-H1 hybrid CPU ONNX INT8 under Audio8 Community
  License v1.0). Covers PyTorch/CUDA CLI and batch JSONL inference, SGLang Omni
  OpenAI-compatible /v1/audio/speech serving (:8010), native C++ llama.cpp GGUF
  runtime (:8080, 3.76 GB F32 bundle), and Windows/Linux 0.1B CPU ONNX INT8
  serving (:8024). Includes zero-dependency Python CLI scripts/audio8_helper.py
  (150-char script chunking to JSONL, reference WAV validation, runtime and
  license selector, HTTP server probe). Use for voice cloning, Indonesian or
  multilingual local TTS narration, or OpenAI-compatible speech APIs.
---

# Audio8 TTS: Compact Zero-Shot Voice-Cloning Speech Synthesis

Upstream repository: `https://github.com/Edge0-AI/Audio8_TTS`.

Audio8 TTS provides compact DualAR / Falcon-H1 text-to-speech checkpoints for
zero-shot voice cloning, spanning PyTorch/CUDA CLI, SGLang Omni high-throughput
serving, native zero-Python `llama.cpp` GGUF inference, and CPU ONNX runtimes.

## 1. Release Family, Languages & Runtime Matrix

| Release | Model ID | Languages | Transformers CLI | SGLang Omni (`:8010`) | ONNX CPU | `llama.cpp` GGUF (`:8080`) | Model License |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **Realistic Air (0.6B)** | `Edge0/Audio8-TTS-Realistic-Air` | **23 languages**: 11 core (Cantonese, Chinese, Dutch, English, French, German, Italian, Japanese, Korean, Polish, Spanish) + **12 added** (Arabic, Finnish, Hindi, **Indonesian**, **Malay**, Norwegian, Portuguese, Russian, Swedish, Thai, Turkish, Vietnamese) | Yes (CUDA rec.) | Yes (`audio8/tts-0.6b`) | **None** | Yes (3.76 GB F32 bundle) | **Apache-2.0** |
| **Preview 0.6B** | `Edge0/Audio8-TTS-Preview-0.6b` | 11 core languages | Yes | Yes (`audio8/tts-0.6b`) | INT4 (`onnx_runtime/`) | No | **Apache-2.0** |
| **Preview 0.1B** | `Edge0/Audio8-TTS-Preview-0.1b` | Primarily Chinese & English (compact Falcon-H1 hybrid) | Yes | Yes (`audio8/tts-0.1b`) | **INT8 (`onnx_runtime_0_1b_int8/`, Win/Linux CPU `:8024`)** | No | **Audio8 Community License v1.0** |

## 2. Zero-Overlap Routing (Audio8 TTS vs Other Hub Skills)

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| Zero-shot voice cloning, Indonesian/Malay or 23-language compact TTS synthesis, OpenAI-compatible `/v1/audio/speech` server, `llama.cpp` TTS, or 0.1B CPU ONNX TTS | **`audio8-tts`** | Authoritative local/self-hosted speech synthesis and voice-cloning skill. |
| Concatenate chunked Audio8 WAV outputs, normalize podcast/social loudness (`-16`/`-14` LUFS), duck background music, or generate captions | `ffmpeg-skill` | Pair `audio8-tts` (generate <=150-char WAV chunks) with `ffmpeg-skill` (`join.py`, `loudness.py`, `audio.py`, `caption.py`). |
| Full 100% offline local video studio with built-in Kokoro/Piper/Supertonic narration, PR/release videos, Manim math, X-ray | `showtime` | Use `showtime` for end-to-end offline video studio workflows; swap in `audio8-tts` WAV tracks when zero-shot voice cloning is needed. |
| Streaming MoE text LLM inference (`edge0-infer`, `localhost:8000/v1`) | `edge0` | Same upstream org (`Edge0-AI`): `edge0` serves text LLMs, `audio8-tts` serves speech TTS. |
| Music/sound diffusion graphs (`ACE-Step 1.5`, `Stable Audio 3`) | `comfyui` | `comfyui` generates music/ambient audio diffusion; `audio8-tts` generates crisp speech & voice cloning. |

## 3. Critical Engineering & Hardware Guardrails

1. **Keep every synthesis chunk <= 150 characters**: Upstream explicitly notes longer inputs degrade speech quality. Always split longer scripts into natural sentence/clause segments using `scripts/audio8_helper.py chunk-text`, synthesize via batch JSONL or HTTP, and join with `ffmpeg-skill/scripts/join.py`.
2. **Always pass `--model` explicitly**: `audio8_tts_infer.py` still defaults to legacy `model/audio8_tts_0_6B_preview/` when `--model` is omitted.
3. **Pin `transformers` to 4.x (`>=4.57.0,<5`)**: Upstream warns Transformers `5.x` can emit invalid all-zero codec codes on this custom-code model.
4. **Do NOT mix ONNX runtimes**: `onnx_runtime_0_1b_int8/` (Falcon-H1 INT8) and `onnx_runtime/` (0.6B INT4) are completely incompatible, and **Realistic Air has NO ONNX export**.
5. **Hardware reality on non-GPU Windows laptops (e.g., 7-8 GB RAM, no CUDA/MSVC)**:
   - For **Indonesian / Malay / 23-language Realistic Air**: run on a Linux/Windows CUDA host (Transformers CLI or SGLang Omni `:8010`) or Linux/macOS `llama.cpp` server (`:8080`) and call `/v1/audio/speech` from this machine. (Upstream notes `llama.cpp` Windows/MSVC build instructions are not yet verified on Windows.)
   - For **local Windows CPU-only testing (EN/ZH)**: `0.1B ONNX INT8` provides native PowerShell scripts (`setup.ps1`, `run_infer.ps1`, `start_server.ps1` on `http://127.0.0.1:8024`).
   - **Windows stdout warning**: Never redirect `llama-tts --stream` raw F32 PCM output using PowerShell `>` text redirection (it corrupts binary PCM); use `cmd.exe` or a binary HTTP/file client.
6. **Voice Cloning Consent Rule**: Only clone reference voices you own or have explicit speaker consent to use, and ensure `--reference-text` matches the spoken words in `--reference-audio` verbatim.

## 4. Zero-Dependency Local Helper CLI (`scripts/audio8_helper.py`)

Runnable locally on any Windows/macOS/Linux host (Python 3 stdlib + optional `ffprobe`):

```powershell
# 1. Split a long Indonesian/English script into <=150-char chunks & write batch JSONL
python skills/audio8-tts/scripts/audio8_helper.py chunk-text --text "Halo! Selamat datang di demo Audio8 TTS..." --out-jsonl prompts.jsonl --reference-audio ref.wav --reference-text "Transkrip tepat audio referensi."

# 2. Validate a candidate reference audio clip (duration, sample rate, channels, transcript)
python skills/audio8-tts/scripts/audio8_helper.py check-reference-audio ref.wav --reference-text "Transkrip tepat audio referensi."

# 3. Recommend the right Audio8 model, runtime path, and license check for your language & hardware
python skills/audio8-tts/scripts/audio8_helper.py select-runtime --lang id --os windows --ram-gb 8 --annual-revenue-usd 500000

# 4. Probe a running local or remote Audio8 HTTP server (:8010 SGLang, :8080 llama-server, :8024 ONNX)
python skills/audio8-tts/scripts/audio8_helper.py probe-server --url http://127.0.0.1:8024
```

## 5. License Separation Guardrail (Mandatory)

1. **Repository code + `Audio8-TTS-Realistic-Air` (0.6B) + `Audio8-TTS-Preview-0.6b` (0.6B)**: **Apache License 2.0** (`LICENSE` & `NOTICE`).
2. **`Audio8-TTS-Preview-0.1b` (0.1B) & `audio8-TTS-0.1B-ONNX-INT8`**: **Audio8 Community License v1.0**.
   - Commercial use is royalty-free **only** for entities whose annual revenue (including parent companies, subsidiaries, and affiliates) is **below US\$2,000,000**.
   - At or above **US\$2,000,000** annual revenue, a separate written commercial license is required.
   - Always check commercial revenue eligibility before recommending `0.1B` for enterprise clients (recommend Apache-2.0 `0.6B Realistic Air` when unrestricted commercial licensing or non-CN/EN languages are needed).

## 6. Deep-Dive Reference

- [`references/inference-and-serving.md`](./references/inference-and-serving.md): Complete CLI & batch JSONL commands, SGLang Omni OpenAI API (`:8010`) + pinned commit + SSE streaming, native `llama.cpp` GGUF (`:8080`) build & streaming contract, and `0.1B` CPU ONNX INT8 (`:8024`) Windows/Linux setup.
