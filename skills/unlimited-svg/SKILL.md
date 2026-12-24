---
name: unlimited-svg
description: "Neural Image-to-SVG vectorization model (baidu/Unlimited-SVG, MIT code, DeepSeek-OCR DeepEncoder 2048x2048 + 0.5B active MoE) for editable multi-thousand-token SVGs via Transformers, vLLM (:10000/v1), HF ZeroGPU, and cpu-safe svg_helper.py."
---

# Unlimited SVG Works (`baidu/Unlimited-SVG`)

Upstream repository: `https://github.com/baidu/Unlimited-SVG` (code licensed under MIT; weights hosted on Hugging Face `baidu/Unlimited-SVG` and ModelScope `baidu/Unlimited-SVG`; paper `arXiv:2612.24780`; benchmark `ernie-research/Unlimited-SVG-Bench`).

**Unlimited SVG Works** is a multimodal neural **Image-to-SVG** model built on DeepSeek-OCR. Its **DeepEncoder** compresses an entire `2048 x 2048` image into **1024 vision tokens** without tiling while preserving fine strokes, small text, and spatial coordinates. On the decoder side, its sparse Mixture-of-Experts (MoE) architecture activates only **~0.5B parameters per token**, sustaining fast generation past **10,000-30,000 SVG tokens** on a single BF16 GPU instead of paying heavy frontier API token bills.

---

## 1. Zero-Overlap Routing (When to Use `unlimited-svg` vs Other Hub Skills)

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| Convert an existing **raster image** (PNG/JPG screenshot, CAD drawing, diagram, chart, illustration, or photo) into a **structured, editable `<svg>`** via neural tracing | **`unlimited-svg`** | Authoritative skill for `baidu/Unlimited-SVG`, 2048x2048 alpha-flattened gray-pad preprocessing, Transformers/vLLM inference, temperature tuning, and `svg_helper.py`. |
| Design a brand-new original **logo, monogram, or wordmark** from a creative brief (with optical refinement and brand sheets) | `logo-design` | Use `logo-design` for original brand identity creation from scratch; use `unlimited-svg` only when vectorizing an existing raster image into editable SVG paths. |
| Author a **cloud/tech stack architecture diagram** or **interactive workflow/ERD/sequence diagram** from code or specs | `stack-diagram` / `archify` | Generate diagrams structurally from source specs via `stack-diagram`/`archify`; use `unlimited-svg` when you only have a raster screenshot/export of a diagram to trace back into SVG. |
| Build reusable hand-coded procedural **Canvas/SVG/3D asset kits** with zero AI generation | `motlab-assets` | `motlab-assets` writes deterministic code-drawn assets; `unlimited-svg` runs neural Image-to-SVG reconstruction. |
| Run general node-graph **image/video/3D diffusion workflows** (Flux, Wan, SAM 3) | `comfyui` | `comfyui` generates/edits raster media and 3D; `unlimited-svg` outputs structured XML `<svg>` vector markup. |

---

## 2. Hardware & Platform Reality Check (Before Running Locally)

Upstream officially validates local inference on **x86-64 Linux + `uv` + Python 3.12 + NVIDIA BF16-capable GPU** (Ampere / Ada / Hopper / Blackwell).

| Host Environment | Recommended Execution Path |
| :--- | :--- |
| **Linux x86-64 + NVIDIA BF16 GPU** | Run **Transformers (`infer_hf.py`)** for quick single runs, or **vLLM (`vllm serve` on `127.0.0.1:10000/v1`)** for faster repeated/batch conversion. See `references/inference-transformers-and-vllm.md`. |
| **Windows / macOS / No NVIDIA BF16 GPU** | Do **not** try to install Linux-only `vllm==0.33.0` + `nvidia-cudnn-cu13` natively on Windows. Instead: (1) use **Hugging Face ZeroGPU Space** (`https://huggingface.co/spaces/akhaliq/Unlimited-SVG-ZeroGPU`) or **ModelScope** (`https://modelscope.cn/models/baidu/Unlimited-SVG`) for free online trials; (2) run a remote Linux BF16 GPU box / WSL2-CUDA host serving vLLM on `:10000/v1` and call it from Windows; (3) run `scripts/svg_helper.py` locally (CPU-safe, stdlib-only for `extract`, `validate`, `probe`, `recommend-temp`). |

---

## 3. Critical Preprocessing & Decoding Contracts

Never skip these three upstream invariants, or output quality drops sharply:

1. **Alpha Flatten -> Gray 2048x2048 Pad (No Tiling)**:
   - Apply `ImageOps.exif_transpose(image)` first so rotated phone photos stay upright.
   - Composite transparent pixels (`RGBA`/`LA`/`PA` or `transparency` info) onto **pure white `(255, 255, 255)`**; otherwise transparent pixels turn black.
   - Pad aspect-preserving to **`(2048, 2048)`** with `BICUBIC` resampling onto **neutral gray `(127, 127, 127)`** (`crop_mode=False`, `base_size=2048`, `image_size=2048`).
2. **Decoding Parameters (No Repetition Penalty / High Token Ceiling)**:
   - Always set `max_new_tokens=30000` (vLLM: `max_tokens=30000`, `--max-model-len 32768`), `no_repeat_ngram_size=0`, and `repetition_penalty=1` (SVG path syntax naturally repeats tokens like `M`, `L`, `C`, `fill=`, `<path d=`; enabling repetition penalty corrupts valid XML!).
   - Prompt format is strictly: `"<image> SVG:"`.
3. **Temperature by Image Type**:
   - **Greedy (`0.0`, default)**: Deterministic baseline (`do_sample=False` in Transformers, `temperature=0` in vLLM).
   - **CAD, diagrams, charts, UI, technical schematics, icons (`0.0 - 0.3`)**: Keeps geometry, alignment, and small text crisp and consistent.
   - **Natural scenes, photos, painterly art (`0.5 - 0.8`)**: Prevents repetitive stroke loops and encourages richer varied strokes.

---

## 4. Quick CLI Workflow (`scripts/svg_helper.py`)

This skill ships a CPU-safe Python 3 CLI helper runnable on Windows, macOS, and Linux (stdlib-only for `recommend-temp`, `extract`, `validate`, `probe`; optional `Pillow` for `prep`):

```powershell
# 1. Get deterministic temperature + decoding recommendation by image kind
python -B skills/unlimited-svg/scripts/svg_helper.py recommend-temp --kind diagram --json
python -B skills/unlimited-svg/scripts/svg_helper.py recommend-temp --kind photo

# 2. Preprocess a raster image to exact upstream 2048x2048 alpha-white + gray-pad PNG (requires Pillow)
python -B skills/unlimited-svg/scripts/svg_helper.py prep input.png -o prepared_2048.png

# 3. Probe a local or remote vLLM Unlimited-SVG server (:10000/v1)
python -B skills/unlimited-svg/scripts/svg_helper.py probe --base-url http://127.0.0.1:10000/v1

# 4. Extract & XML-validate <svg>...</svg> from raw model output (output.txt / output-vllm.txt)
python -B skills/unlimited-svg/scripts/svg_helper.py extract output.txt -o output.svg

# 5. Audit any existing .svg file for valid XML, viewBox, and element counts
python -B skills/unlimited-svg/scripts/svg_helper.py validate output.svg --json
```

---

## 5. Benchmark & Quality Expectations (`Unlimited SVG Bench`)

On the 500-image, 15-category **Unlimited SVG Bench** (`22,796` visual checks, `Overall = 0.50 * Visual P + LPIPS + PSNR`):
- **Unlimited SVG (~0.5B active MoE)**: **68.6/100** overall (Visual P `70.9`, LPIPS `18.2/25`, PSNR `14.9/25`).
- Strongest on **Layout (`87.0%`)** and **Actions (`74.3%`)**; weakest on fine-grained **Attributes (`60.8%`)** -> always inspect complex text/attribute details after tracing and clean up with an SVG editor or post-pass when shipping production UI assets.
- Beats much larger general frontier models (Claude Opus 5.5 `46.6`, Qwen4 Max `45.8`) while trailing only GPT-6.2 Astra (`77.7`) and Gemini 4 Carbon (`76.4`) at a fraction of active compute.

---

## 6. Deep Reference & Licensing

- Full Transformers (`infer_hf.py`) + vLLM (`deepseek_ocr.py` 2048 patch, `vllm serve`, `infer_vllm.py`) setup, cloud/ZeroGPU fallbacks, and troubleshooting: see [`references/inference-transformers-and-vllm.md`](./references/inference-transformers-and-vllm.md).
- Upstream repository code license: **MIT License** (`Copyright (c) 2026 Baidu`, see [`LICENSE`](./LICENSE)). When bundling or redistributing model weights commercially, also verify the model card license on Hugging Face (`baidu/Unlimited-SVG`).
