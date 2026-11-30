---
name: voxcpm
description: >-
  Open-source tokenizer-free multilingual TTS, natural-language Voice Design,
  Controllable Voice Cloning, Ultimate Cloning, 48kHz studio audio synthesis,
  word/char timestamps, and LoRA/SFT fine-tuning using OpenBMB/VoxCPM2 (2B,
  30 languages including Indonesian, Malay, English, Chinese + 9 dialects,
  Apache-2.0 weights and code). Covers Python API, `voxcpm` CLI (`design`,
  `clone`, `batch`, `--timestamps`), Gradio Web Demo (`:8808`), high-throughput
  GPU serving (`Nano-vLLM`, `vLLM-Omni` OpenAI-compatible `/v1/audio/speech`),
  on-device C++ GGUF (`llama.cpp-omni`), and bundled zero-dependency helper CLI
  (`scripts/voxcpm_helper.py`). Use whenever the user asks for VoxCPM/VoxCPM2,
  48kHz multilingual TTS, creating a new voice from a text description without
  reference audio (Voice Design), controllable emotion/pace cloning, LoRA TTS
  fine-tuning, or Apache-2.0 commercial-ready voiceover generation.
---

# VoxCPM2: Tokenizer-Free Multilingual TTS & Voice Design (`voxcpm`)

> **Upstream Source**: [`OpenBMB/VoxCPM`](https://github.com/OpenBMB/VoxCPM) (Apache-2.0 License for both code and weights, bundled in [`LICENSE`](./LICENSE)).
> **Model Flagship**: **VoxCPM2** (`openbmb/VoxCPM2`, 2B parameters on MiniCPM-4 + AudioVAE V2, ~8 GB VRAM, 16kHz input -> **48kHz native studio output**, **30 languages** without language tags + 9 Chinese dialects).

---

## 1. Progressive Disclosure: References & Bundled Helper CLI

Load ONLY the reference file needed for your current task:

| Need / Task | File to Read / Run | Purpose |
| :--- | :--- | :--- |
| Preflight check (Python 3.10-3.12, GPU/CUDA, `voxcpm`, FFmpeg), prompt formatting, reference WAV check, batch chunking, & server probe | [`scripts/voxcpm_helper.py`](./scripts/voxcpm_helper.py) | Zero-dependency Python stdlib CLI usable on Windows/macOS/Linux before installing PyTorch |
| Exact `voxcpm` CLI subcommands (`design`, `clone`, `batch`, `--timestamps`), Python API, streaming, `vLLM-Omni` `/v1/audio/speech`, & `llama.cpp-omni` GGUF | [`references/cli-and-api.md`](./references/cli-and-api.md) | Verified CLI flags from `src/voxcpm/cli.py`, streaming code, and HTTP/GGUF invocation |
| LoRA / SFT fine-tuning (`conf/voxcpm_v2/`), VoxCPM2 vs 1.5 vs 0.5B matrix, & runtime decision tree (CUDA vs Metal vs CPU/GGUF vs Remote) | [`references/finetune-and-deployment.md`](./references/finetune-and-deployment.md) | Hardware sizing, VRAM/RTF table, and LoRA training configs (5-10 min audio) |

---

## 2. Three Synthesis Modes & Strict CLI Validation Rules

Never mix mutually exclusive flags verified in upstream `src/voxcpm/cli.py`:

| Mode | Required Inputs | Optional Control (`--control`) | Exact CLI Subcommand |
| :--- | :--- | :--- | :--- |
| **1. Voice Design** (no ref audio) | `--text` (any of 30 languages) | Allowed: `(description)text` or `--control "..."` | `voxcpm design --text "..." --control "Warm young Indonesian narrator" --output out.wav` |
| **2. Controllable Cloning** (VoxCPM2 only) | `--text` + `--reference-audio ref.wav` | Allowed: steer pace, tone, or emotion while keeping timbre | `voxcpm clone --text "..." --reference-audio ref.wav --control "slightly faster, cheerful tone" --output out.wav` |
| **3. Ultimate Cloning** (audio continuation) | `--text` + `--prompt-audio ref.wav` + `--prompt-text "..."` (or `--prompt-file`) | **FORBIDDEN** (`--control` cannot be used with `--prompt-text`/`--prompt-file`) | `voxcpm clone --text "..." --prompt-audio ref.wav --prompt-text "exact ref transcript" --reference-audio ref.wav --output out.wav` |

**Critical Rules from `src/voxcpm/cli.py`**:
- `--reference-audio` works **only on VoxCPM2** (VoxCPM1.5 / 0.5B support continuation `--prompt-audio` + `--prompt-text` only).
- `--cfg-value`: `0.1 - 10.0` (recommended `1.0 - 3.0`, default `2.0`).
- `--inference-timesteps`: `1 - 100` (recommended `4 - 30`, default `10`).
- Voice Design and Controllable Cloning can vary between runs; generate 1-3 seeds (`--seed 42`) to select the best take.
- Optional word/character timestamps require `pip install "voxcpm[timestamps]"` (`stable-ts`), then pass `--timestamps --timestamp-level word|char --timestamp-language <iso>`.

---

## 3. Supported Languages (30 Official + 9 Chinese Dialects)

Arabic (`ar`), Burmese (`my`), Chinese (`zh`), Danish (`da`), Dutch (`nl`), English (`en`), Finnish (`fi`), French (`fr`), German (`de`), Greek (`el`), Hebrew (`he`), Hindi (`hi`), **Indonesian (`id`, 1.08% WER / 80.0 SIM)**, Italian (`it`), Japanese (`ja`), Khmer (`km`), Korean (`ko`), Lao (`lo`), **Malay (`ms`, 1.75% WER)**, Norwegian (`no`), Polish (`pl`), Portuguese (`pt`), Russian (`ru`), Spanish (`es`), Swahili (`sw`), Swedish (`sv`), Tagalog (`tl`), Thai (`th`), Turkish (`tr`), Vietnamese (`vi`).
Chinese dialects: Sichuanese, Cantonese, Wu, Northeastern, Henan, Shaanxi, Shandong, Tianjin, Minnan. No explicit language tag is required in the prompt text.

---

## 4. Preflight & Zero-Dependency Local Helper (`scripts/voxcpm_helper.py`)

Run with `python -B` on Windows to avoid creating `__pycache__/` inside `skills/voxcpm/`:

```powershell
# 1. Inspect Python 3.10-3.12 availability, GPU/CUDA, FFmpeg, voxcpm CLI, & recommended backend
python -B skills/voxcpm/scripts/voxcpm_helper.py preflight

# 2. Validate mode/flags and emit ready-to-run CLI + Python + vLLM-Omni commands
python -B skills/voxcpm/scripts/voxcpm_helper.py format-prompt --mode design --lang id --control "Wanita muda Indonesia, suara hangat dan jelas, tempo sedang" --text "Selamat datang di studio narasi lokal." --output out.wav

# 3. Inspect a reference audio clip via ffprobe before cloning (checks >=16kHz, duration 3-15s)
python -B skills/voxcpm/scripts/voxcpm_helper.py check-ref speaker.wav

# 4. Split a long script into clean sentence-bounded lines for `voxcpm batch`
python -B skills/voxcpm/scripts/voxcpm_helper.py prepare-batch script.txt -o batch_input.txt --max-chars 260

# 5. Probe a live vLLM-Omni (:8000) or Gradio Web Demo (:8808) endpoint
python -B skills/voxcpm/scripts/voxcpm_helper.py probe-server --url http://127.0.0.1:8000
```

---

## 5. Runtime Selection & Windows Gotchas

1. **Python Version Constraint (`3.10 <= Python < 3.13`)**:
   - Upstream `pip install voxcpm` targets Python `3.10 - 3.12` + PyTorch >= 2.5.0 + CUDA >= 12.0.
   - On Windows machines where default `python` is `3.14`, create an isolated venv with `uv`:
     ```powershell
     uv venv .venv-voxcpm --python 3.12
     .venv-voxcpm\Scripts\activate
     uv pip install voxcpm
     ```
2. **No NVIDIA GPU / CPU-Only Laptop**:
   - Standard PyTorch VoxCPM2 (2B) requires ~8 GB NVIDIA VRAM for fast generation (~0.30 RTF on RTX 4090).
   - On CPU-only Windows/Linux or Apple Silicon without CUDA, pick one of:
     - **On-device C++ GGUF**: [`llama.cpp-omni`](https://github.com/tc-mb/llama.cpp-omni) (`voxcpm2-cli` with `VoxCPM2-BaseLM-Q8_0.gguf` + `VoxCPM2-Acoustic-F16.gguf` on CPU/Metal/Vulkan/CUDA) or `VoxCPM-ONNX`.
     - **Remote GPU API**: Host `vllm serve openbmb/VoxCPM2 --omni --port 8000` on a GPU box and call its OpenAI-compatible `POST /v1/audio/speech` endpoint.
     - **Ultra-light local CPU fallback**: Route to [`audio8-tts`](../audio8-tts/SKILL.md) (`0.1B` ONNX INT8 CPU) when sub-second CPU speed matters more than 48kHz Voice Design.

---

## 6. Zero-Overlap Routing Within the Agentic AI Hub

| Need / Workload | Primary Hub Skill | Boundary / Pairing Notes |
| :--- | :--- | :--- |
| 48kHz studio multilingual TTS (30 languages incl. Indonesian/Malay), **Voice Design from text description**, Controllable/Ultimate Cloning, word timestamps, LoRA fine-tuning, or vLLM-Omni `/v1/audio/speech` (Apache-2.0) | **`voxcpm`** | Best overall open-source commercial voiceover studio when >=8 GB GPU, Apple Metal GGUF, or remote vLLM-Omni is available |
| Ultra-compact 0.6B (`Realistic Air`, Apache-2.0) or 0.1B CPU-only ONNX INT8 zero-shot cloning (`<=150` char chunks) | [`audio8-tts`](../audio8-tts/SKILL.md) | Pick when targeting very low VRAM or fast pure-CPU Windows laptops without GGUF compilation |
| Paid ElevenLabs multi-character anime voices + lip-synced H3 shots | [`make-an-anime`](../make-an-anime/SKILL.md) | Managed Fal.ai anime pipeline |
| Video production needing a commercial-safe voiceover track + word timestamps | [`brief2mp4`](../brief2mp4/SKILL.md) / [`remocn`](../remocn/SKILL.md) / [`motion-video-production`](../motion-video-production/SKILL.md) | Generate 48kHz WAV + timestamps in `voxcpm` (commercial Apache-2.0 alternative to non-commercial F5-TTS), then feed into video pipeline |
| Post-processing loudness (`-14 LUFS`), ducking, silence cutting, or video muxing | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) / [`herk-edit-kit`](../herk-edit-kit/SKILL.md) | Mix generated `voxcpm` WAV cleanly into video timelines |

---

## 7. Safety, Consent & Ethical Guardrails

1. **Explicit Consent for Voice Cloning**: NEVER clone a real person's voice without confirmed permission. For fictional or brand characters, prefer **Voice Design** (text description, zero real-person audio needed).
2. **Anti-Impersonation & Disclosure**: Strictly forbidden for fraud, impersonation, or disinformation. Disclose AI-generated speech clearly in published media where required by platform or local policy.
3. **License Clarity**: Both VoxCPM2 code and weights are **Apache-2.0** (free for commercial use). Community ecosystem tools (`llama.cpp-omni`, `vLLM-Omni`, `Nano-vLLM-VoxCPM`, `ComfyUI-VoxCPM`) carry their own repository licenses; verify before redistributing.
