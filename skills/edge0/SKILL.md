---
name: edge0
description: >-
  Open-source streaming Mixture-of-Experts (MoE) LLM inference framework
  (Edge0-AI/Edge0 v0.3.2, Apache-2.0 code + MIT edge0-strata) running large
  sparse and latent MoE models (Edge0-145B, Edge0-120B, Edge0-35B) via SSD
  expert offload, Recover-LoRA, and prerouter prediction behind a unified CLI
  (edge0-infer) and OpenAI/Anthropic-compatible local HTTP server
  (http://127.0.0.1:8000/v1). Includes a zero-dependency Python helper CLI
  (scripts/edge0_client_check.py) to probe local/remote Edge0 servers, validate
  model.json/Strata configs, and plan VRAM/RAM residency budgets. Use when
  deploying, configuring, tuning, or integrating Edge0 local/LAN LLM servers,
  SSD expert offloading (--mmap-experts, --resident-budget-gib), dual-GPU
  expert tiers (--peer-device), or OpenAI/Anthropic SDK clients against Edge0.
---

# Edge0: Streaming MoE LLM Inference Framework

Upstream repository: `https://github.com/Edge0-AI/Edge0` (inspected at v0.3.2).

Edge0 runs large sparse and latent Mixture-of-Experts (MoE) language models on
consumer hardware by keeping peak memory bounded by the active expert subset
instead of total parameter count, streaming cold experts from host RAM or SSD on
demand.

## 1. Two-Layer Architecture (`edge0-infer` + `edge0-strata`)

A single CLI binary (`edge0-infer`) dispatches automatically based on the target
folder's `model.json`:

| Engine Layer | Supported Models | How `edge0-infer` Detects It | Supported Commands | Backends |
| :--- | :--- | :--- | :--- | :--- |
| **Native GGML engine** (`edge0-infer/`) | `edge0-35b` (`Edge0-35B-A3B-preview`), `edge0-8b` (planned) | `model.json` contains `"format_version"` | `run`, `chat`, `serve`, `inspect`, `describe`, `tokenize`, `prompt`, `bench`, `info` + C++ library `edge0::edge0` | macOS Metal/CPU, iOS Metal, Android CPU, Linux CPU, Windows CPU/Vulkan |
| **Delegated `edge0-strata`** (`edge0-strata/`, Strata fork) | `Edge0-145B` (`edge0-145b-q3k`, `edge0-145b-fp4`), `Edge0-120B` (`edge0-120b-q3k`, `edge0-120b-fp4`) | `model.json` has `"model_name"` without `"format_version"` | `serve`, `chat`, `inspect` (not `run`, `bench`, `tokenize`, `prompt`, `forward`) | Linux NVIDIA (CUDA 13), Windows NVIDIA (CUDA 13), macOS Apple Silicon (Metal), experimental AMD ROCm/HIP |

Key architectural notes:
- **Latent MoE (`145B` / `120B`)**: Derived from `Qwen3.8-Flash-Next` (48 layers, 512 routed experts + 1 shared expert per layer, `top_k=10`, hybrid linear + indexed attention, 51.2B FP8 PLE n-gram table, 1.26B MTP speculative draft head, 256K context). Attention stays at 2560 width while expert inputs are compressed to latent width `1792` (`145B`, 10.12B active) or `1280` (`120B`, 8.64B active).
- **Streaming Sparse MoE (`35B`)**: Uses SSD expert offload into a fixed per-layer slot pool (~3.4 GiB physical peak on Apple M5, ~2.86 GiB working set on Windows CPU) + trained prerouter (predicts next-token routing one step ahead, up to +59% decode gain) + Recover-LoRA int4 distillation adapters.

## 2. Zero-Overlap Routing (When to Use `edge0` vs Other Hub Skills)

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| Deploy, tune, or connect apps to local/LAN `Edge0` streaming MoE models (`edge0-infer`, `edge0-strata`, OpenAI/Anthropic local server) | **`edge0`** | Authoritative skill for `edge0-infer`, `edge0-strata`, SSD expert offload, VRAM/RAM budgeting, and server client checks. |
| Prompt design, tool-calling JSON schemas, token budget architecture, prompt-injection defense | `ai-engineer` role | Use `ai-engineer` for prompt/agent contracts; pair with `edge0` when the backing LLM runtime is an Edge0 server. |
| Classical ML, PyTorch training, YOLOv8/v11 vision, ONNX INT8 export, FastAPI/WebGPU inference | `ml-vision` | `ml-vision` covers custom ML/CV training and ONNX/WebGPU/TFLite; `edge0` covers pre-trained streaming MoE LLM serving. |
| Application backend APIs, DB schemas, auth, Redis locking, service layers | `backend` | `backend` builds the app server; `edge0` runs or connects the local/LAN LLM inference sidecar at `http://127.0.0.1:8000/v1`. |
| Monitor local Claude Code / Codex coding sessions | `habblaud` | `habblaud` monitors coding agents on `:4747`; `edge0` serves LLM inference on `:8000`. |
| 100% offline local video studio / local TTS narration | `showtime` | `showtime` handles offline video/TTS rendering; `edge0` is strictly for streaming MoE LLM inference. |

## 3. Hardware Reality Check Before Building Locally

Always check host RAM, disk space, GPU, and toolchain before recommending a local build or model load:
- **Low-RAM / Non-GPU Windows laptops (e.g., 8 GB RAM, no NVIDIA GPU, no CMake/MSVC)**:
  - Do **not** attempt to build `edge0-strata` or load `145B`/`120B` weights locally (Q3_K weights alone are 27.98-40.81 GiB; NVFP4 is 32.96-47.79 GiB).
  - Recommended paths on constrained hosts:
    1. Connect as an OpenAI/Anthropic SDK client to a remote GPU/Mac machine running `edge0-infer serve` (with `--api-key-file` on LAN).
    2. Use the prebuilt **Edge0 Chat** desktop release from `https://github.com/Edge0-AI/Edge0/releases` if targeting `edge0-35b` on a host with >= 42 GB free disk space.
    3. Use `scripts/edge0_client_check.py` locally (CPU-only, zero dependencies) to validate configs, estimate VRAM/RAM budgets, and probe remote servers.
- **Measured test budgets for `145B` / `120B`** (from upstream docs, test limits not hard minimums):
  - Full residency on 24 GB RTX 5090 D:
    - `145B Q3_K` (40.81 GiB weights): 23.14 GiB VRAM + 31.28 GiB host RAM
    - `145B NVFP4` (47.79 GiB weights): 23.25 GiB VRAM + 38.27 GiB host RAM
    - `120B Q3_K` (27.98 GiB weights): 22.93 GiB VRAM + 18.40 GiB host RAM
    - `120B NVFP4` (32.96 GiB weights): 23.02 GiB VRAM + 23.40 GiB host RAM
  - Constrained SSD-offload test condition: **16 GiB VRAM + 20 GiB host RAM** (verified for `145B Q3_K`, `120B Q3_K`, and `120B NVFP4`; not reported for `145B NVFP4`).
  - Apple Silicon Metal: tested on Apple M2 Ultra (default context `32768`, `ple-io=direct`, writable model folder required on first start to generate `mtp-q2_0.gguf`).

## 4. Quick Workflows

### A. Validate a Model Folder & Start `edge0-infer serve`

```bash
# 1. Inspect folder completeness without loading weights (exit 0 when ok=true)
edge0-infer inspect --model /path/to/Edge0-145B-q3k --json

# 2. Start OpenAI + Anthropic-compatible server on http://127.0.0.1:8000/v1
edge0-infer serve --model /path/to/Edge0-145B-q3k

# 3. Low-RAM / constrained VRAM tuning via repeated --strata-arg pairs
edge0-infer serve --model /path/to/Edge0-145B-q3k \
  --strata-arg --vram-reserve-mib --strata-arg 2048 \
  --strata-arg --resident-budget-gib --strata-arg 20 \
  --strata-arg --kv-resident --strata-arg 32768

# 4. LAN listener (non-loopback ALWAYS requires --api-key-file)
edge0-infer serve --model /path/to/Edge0-145B-q3k \
  --host 0.0.0.0 --port 8000 --api-key-file /secure/path/edge0.key
```

Windows PowerShell notes:
- Use `build\windows\bin\edge0-infer.exe` and `$env:EDGE0_145B = "C:\path\to\Edge0-145B-q3k"`.
- Never pass `--option=value` to `--strata-arg`; always split option and value into two `--strata-arg` words.
- Do not run `edge0-infer chat` and `edge0-infer serve` simultaneously on the same GPU (`chat` spawns its own `edge0-strata` process).

### B. Connect from Python SDKs (Pinned Upstream Versions)

```python
# OpenAI SDK (upstream validated with openai==3.26.1)
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="local-dev")
resp = client.chat.completions.create(
    model="edge0_145b",  # or edge0_120b / edge0_35b (or custom --alias)
    messages=[{"role": "user", "content": "Summarize streaming MoE routing."}],
    max_tokens=256,
)
print(resp.choices[0].message.content)
```

```python
# Anthropic SDK (upstream validated with anthropic==2.8.0)
from anthropic import Anthropic

client = Anthropic(base_url="http://127.0.0.1:8000", api_key="local-dev")
msg = client.messages.create(
    model="edge0_145b",
    max_tokens=256,
    messages=[{"role": "user", "content": "Explain SSD expert offload."}],
)
print(msg.content)
```

### C. Local CPU-Safe Helper CLI (`scripts/edge0_client_check.py`)

This skill ships a zero-dependency Python 3 stdlib tool runnable on any workstation (including non-GPU Windows):

```powershell
# 1. Estimate hardware fit & recommended launch flags
python skills/edge0/scripts/edge0_client_check.py plan-memory --tier 145b-q3k --vram-gb 16 --ram-gb 20 --os linux

# 2. Validate a model folder, model.json, or custom Strata two-GPU/vision config
python skills/edge0/scripts/edge0_client_check.py check-model-json /path/to/model.json

# 3. Probe a running local or remote Edge0 server (/health, /v1/models, /status)
python skills/edge0/scripts/edge0_client_check.py probe-server --url http://127.0.0.1:8000
```

## 5. License Separation Guardrail (Mandatory)

Never conflate Edge0's framework license with its model weights license:
1. **Framework code (`edge0-infer/` and root)**: **Apache License 2.0** (full copy in `LICENSE`; third-party notices in `NOTICE`).
2. **`edge0-strata/` and vendored libraries** (Strata fork, GGML, llama.cpp tokenizer, cpp-httplib, nlohmann/json): **MIT License**.
3. **Model weights (`Edge0-145B`, `Edge0-120B`, `Edge0-35B`, adapters)**: **Edge0 Community Model License 1.0** plus upstream **Qwen Community License 1.0** (for Qwen3.8 / Qwen3.6 lineage) or Ling upstream terms (`8B`).
   - **Permitted**: personal use, research, education, modification, noncommercial sharing, internal use, and commercial use of generated outputs.
   - **Requires separate written Edge0 permission** (`info@edge0.ai`) AND compliance with Qwen upstream terms:
     - Paid model distribution, sales, or commercial bundles whose principal value is model access.
     - Commercial hosted inference or fine-tuning services (fee, subscription, ad, or sponsorship funded).
     - Independent commercial coding or office assistants (server-hosted or on-device).

Always warn stakeholders when an architecture proposal involves hosting Edge0 weights as a commercial API or commercial coding/office assistant.

## 6. Deep-Dive References

Read on demand when needed:
- [`references/local-server-api.md`](./references/local-server-api.md): Full HTTP endpoint contract (`/health`, `/status`, `/v1/models`, Chat, Responses, Messages, token counting), LAN auth rules, error status codes, engine metrics extensions, and native vs delegated behavioral differences.
- [`references/build-and-memory-tuning.md`](./references/build-and-memory-tuning.md): Platform build instructions (Linux/Windows CUDA 13, macOS Metal, Windows Vulkan, Android, experimental AMD HIP), memory/residency flags, dual-GPU `--peer-device 1` config, `strata-vision` setup, and required model folder manifests.
