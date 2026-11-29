---
name: comfyui
description: >-
  Modular node-graph AI media generation engine (Comfy-Org/ComfyUI v0.46.0,
  GPL-3.0 core) for local, cloud, and API-driven image, video, audio, 3D,
  vision, and multimodal workflows (Flux, SDXL/SD3.5, Qwen Image, Wan 2.1/2.2,
  LTX-Video, HunyuanVideo, ACE-Step, Hunyuan3D, SAM 3, Depth Anything 3).
  Covers local HTTP/WebSocket API automation (:8188), API Prompt JSON vs Canvas
  UI JSON validation, extra_model_paths.yaml, ComfyUI-Manager, offline privacy
  flags (--offline, --disable-partner-nodes), PNG embedded workflow extraction,
  and v0.46.0 DynamicVRAM troubleshooting. Includes zero-dependency Python CLI
  (scripts/comfyui_helper.py). Use when building, validating, troubleshooting,
  or integrating ComfyUI workflows, servers, Comfy CLI, or Comfy MCP.
---

# ComfyUI: Modular Node-Graph AI Media Engine

Upstream repository: `https://github.com/Comfy-Org/ComfyUI` (inspected at v0.46.0).

ComfyUI executes directed acyclic graphs (DAGs) of media-generation nodes with
asynchronous queueing, partial graph re-execution, DynamicVRAM, and
asynchronous weight streaming (capable of running large diffusion models on as
little as 4 GB VRAM + 8 GB RAM on supported GPUs).

## 1. Supported Modalities & Ecosystem (v0.46.0)

- **Image Generation & Editing**: Stable Diffusion 1.5, SDXL, SD3.5, Flux.1/2/3, Flux Kontext, Qwen Image & Qwen Image Edit, Z-Image, Hunyuan Image 2.1, HiDream, Lumina Image 2.0, Chroma, Kandinsky 5, OmniGen2.
- **Video & Audio-Video**: Wan 2.1 / 2.2, LTX-Video 2 / 2.3, LTX-AV, HunyuanVideo 1.5, Kandinsky 5 Video, CogVideoX, Cosmos Predict2, Mochi, MiniMax H3.
- **Audio**: ACE-Step 1.5, Stable Audio 3, MiniMax Music 3, Yue 2.
- **3D & Vision**: Hunyuan3D 2.1, TripoSplat, SeedVR2, SUPIR, Depth Anything 3, MoGe, SAM 3 / 3.1, RT-DETRv4, BiRefNet.
- **Text / VLM**: Gemma 3 / 4, Qwen3 / Qwen3.5 / Qwen3-VL.
- **High Bit-Depth Media**: 16-bit PNG, 32-bit EXR, 10-bit AVIF, and HDR workflows.
- **Product Ecosystem**: Comfy Desktop (recommended local install), Windows Portable builds, `comfy-cli` (`pip install comfy-cli && comfy install`), Comfy Cloud, Developer Platform, App Mode, Comfy Agent, and Comfy MCP.

## 2. Zero-Overlap Routing (ComfyUI vs Other Hub Skills)

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| Build, debug, validate, or automate ComfyUI node graphs, `:8188` HTTP/WebSocket API, `extra_model_paths.yaml`, ComfyUI-Manager, or PNG workflow recovery | **`comfyui`** | Authoritative skill for ComfyUI engine operations, workflow JSON graphs, and server automation. |
| Prepare frame-0 masks, reference bundles, and CSV jobs for Wan2.1 character replacement | `mocha` | `mocha` owns MoCha mask/reference prep (`prepare_mocha_job.py`) and pairs with ComfyUI `WanVideoWrapper`. |
| Pick structured pose, depth-pose, outfit, lighting, or scene references | `posewear` | `posewear` supplies curated reference briefs/images that feed into ComfyUI ControlNet/IP-Adapter/reference nodes. |
| Edit timeline-based brand films with BYOK cloud APIs (fal.ai, Atlas Cloud, Suno) | `openmotion` | `openmotion` is a visual timeline studio; `comfyui` is the local/remote node-graph inference engine. |
| Deterministic 100% code-rendered motion/explainer videos without diffusion | `motlab` / `showtime` / `hyperframes` | Use code-as-video engines when pixel-exact typography/UI determinism is required instead of diffusion sampling. |
| Local streaming MoE LLM text serving (`localhost:8000/v1`, OpenAI/Anthropic API) | `edge0` | `edge0` serves streaming MoE LLMs (`edge0-infer`); `comfyui` serves multimodal media graphs (`:8188`). |
| Custom PyTorch model training, YOLO detection, ONNX INT8 / WebGPU deployment | `ml-vision` | `ml-vision` covers training/exporting custom ML/CV models; `comfyui` orchestrates pre-trained generative pipelines. |

## 3. Hardware Reality & Upstream Performance Rules

Check host hardware before advising a local ComfyUI install:
- **Constrained / Non-GPU Laptops (e.g., 7-8 GB RAM, no NVIDIA/AMD/Intel/Apple GPU, no PyTorch)**:
  - Do **not** run heavy image/video diffusion graphs locally on CPU (`--cpu` is viable only for smoke tests or tiny graphs).
  - Recommended paths: connect via HTTP/WebSocket API (`:8188`) to a LAN/cloud GPU host, use **Comfy Cloud** or **Comfy Developer Platform**, and run `scripts/comfyui_helper.py` locally (CPU-only, zero dependencies) to validate workflows and inspect PNG metadata.
- **Local GPU Requirements**:
  - Python **3.13** recommended (`3.14` works, but some custom nodes lag behind).
  - PyTorch `>= 2.7` minimum; NVIDIA 20-series+ requires **`cu130` or newer** (update if PyTorch is older than 6 months).

### 4 Mandatory Upstream Troubleshooting Rules (Anti-Slop)
1. **Remove legacy CLI performance flags**: Do not copy outdated internet flag recipes (`--lowvram`, manual attention flags, `--disable-smart-memory`). Modern ComfyUI DynamicVRAM + async offload outperforms legacy flags; flags often hurt speed.
2. **Avoid GGUF diffusion nodes/models when native formats exist**: Upstream reports native quantized formats (`convrot int8`, `w6a8`) are **>2x faster** than GGUF custom-node loaders.
3. **Isolate broken environments cleanly**: Run `python main.py --disable-all-custom-nodes` (or `--whitelist-custom-nodes <folder>`) before blaming ComfyUI core.
4. **Enforce offline privacy explicitly**: Pass `--offline` to disable paid partner API nodes AND block frontend external requests via strict CSP, or `--disable-partner-nodes` to disable only paid API nodes.

## 4. Critical API Rule & Helper CLI (`scripts/comfyui_helper.py`)

### API Prompt Graph vs Canvas UI JSON (Most Common Bug)
- `POST http://127.0.0.1:8188/prompt` accepts **ONLY** the **API Prompt format** (`File -> Export (API)` in ComfyUI), where top-level keys are node ID strings (`"3": {"class_type": "KSampler", "inputs": {...}}`).
- Passing a regular Canvas UI export (`{"nodes": [...], "links": [...]}`) to `/prompt` always fails! Validate first with `scripts/comfyui_helper.py validate-workflow --require-api`.
- **Network Security Note**: Keep `--listen 127.0.0.1` by default. Never expose ComfyUI directly on `0.0.0.0` to untrusted networks without TLS (`--tls-keyfile`/`--tls-certfile`) and an authenticating reverse proxy (ComfyUI has no built-in user login). Never hardcode `api_key_comfy_org` in committed workflows; inject it from an environment variable at runtime.

### Zero-Dependency Local Helper CLI

```powershell
# 1. Probe a local or remote ComfyUI server (/system_stats, /queue, optional /object_info/<Node>)
python skills/comfyui/scripts/comfyui_helper.py probe-server --url http://127.0.0.1:8188

# 2. Validate workflow JSON (distinguishes API prompt vs UI canvas, checks dangling node links & models)
python skills/comfyui/scripts/comfyui_helper.py validate-workflow path/to/workflow_api.json --require-api

# 3. Extract embedded ComfyUI prompt/workflow JSON directly from a generated PNG (no Pillow needed)
python skills/comfyui/scripts/comfyui_helper.py extract-png-workflow output.png --out-prompt prompt.json

# 4. Validate extra_model_paths.yaml folder keys and optionally check local path existence
python skills/comfyui/scripts/comfyui_helper.py check-model-paths extra_model_paths.yaml
```

## 5. License Separation Notice (Mandatory)

- **ComfyUI Core (`Comfy-Org/ComfyUI`)**: Licensed under **GNU GPL-3.0** (strong copyleft). Do **not** copy ComfyUI core Python source files directly into closed-source or non-GPL repositories; integrate cleanly over the local HTTP/WebSocket API (`:8188`), `comfy-cli`, Comfy MCP, or standalone Comfy Desktop / Comfy Enterprise distributions.
- **Custom Nodes & Model Weights**: Each custom node repo and downloaded checkpoint/LoRA/video model carries its own separate license (Apache-2.0, MIT, Flux Non-Commercial, CreativeML, etc.); verify model licenses before commercial production use.

## 6. Deep-Dive References

Read on demand when needed:
- [`references/api-and-workflows.md`](./references/api-and-workflows.md): Local HTTP/WebSocket API contract (`/prompt`, `/ws`, `/history`, `/view`, `/upload/image`, `/object_info`), API vs Canvas JSON schema, dynamic seed/prompt mutation, partner API key injection, and prompt syntax.
- [`references/install-and-operations.md`](./references/install-and-operations.md): Installation paths (Desktop, Portable, `comfy-cli`, NVIDIA `cu130`, AMD ROCm Linux/Windows, Intel XPU, Apple Silicon), ComfyUI-Manager v4, canonical `extra_model_paths.yaml` keys, and v0.46.0 CLI flags.
