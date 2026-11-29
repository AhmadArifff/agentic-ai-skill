# Edge0 Build, Memory Tuning, Multi-GPU & Vision Reference

Reference distilled from `Edge0-AI/Edge0` (`edge0-strata/EDGE0.md`, `edge0-infer/docs/getting-started.md`, `edge0-infer/docs/edge0-145b.md`, `docs/models/edge0-145b.md`, and `README.md`, v0.3.2).

## 1. Required Model Folder Files

### A. Delegated Latent-MoE Folders (`145B` / `120B`)

Each folder holds one model and one expert format. `edge0-infer` reads only `model_name` from `model.json`:
- `edge0-145b-q3k` -> alias `edge0_145b` (`q3k`, 40.81 GiB weights)
- `edge0-145b-fp4` -> alias `edge0_145b` (`fp4`, 47.79 GiB weights)
- `edge0-120b-q3k` -> alias `edge0_120b` (`q3k`, 27.98 GiB weights)
- `edge0-120b-fp4` -> alias `edge0_120b` (`fp4`, 32.96 GiB weights)

Required flat files inside the model folder:
- `model.json`
- `experts.bin`, `labels.bin`, `dense.bin`, `index.txt`, `native_experts.txt`
- `scales/` (required **only** for `-q3k` folders)
- `latent_dense_q8.bin` (required for default `--model-option du=q8`) or `latent_dense_q4.bin` (for `--model-option du=q4`)
- `model-skeleton.gguf`, `ple-fp8.gguf`, `profile.bin`
- `mtp/`, `tokenizer/`
- Optional vision encoder: `mmproj-BF16.gguf`
- macOS Metal first-start side effect: writes `mtp-q2_0.gguf` into the model folder (folder must be writable).

### B. Native Engine Folder (`edge0-35b`)

- `model.json` contains `"format_version"`.
- Needs ~18 GB for original Hugging Face / ModelScope weights + ~20 GB for converted assets + conversion scratch (~42 GB disk headroom).
- Convert via `edge0-infer/tools/assets` (`uv sync --project tools/assets`).

## 2. Build Matrix

Pinned `llama.cpp` commit required by `edge0-strata`:
`3cf03257f219afbe7334045ff7c6a06ac68c627d`

### Linux (NVIDIA, CUDA 13)

1. Unpack pinned `llama.cpp` into `edge0-strata/third_party/llama.cpp`.
2. Build `edge0-strata` (`CMake 3.24+`, `Ninja`, CUDA 13 toolkit, `uv`):
   ```bash
   cd edge0-strata
   cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release \
     -DCMAKE_CUDA_ARCHITECTURES=native -DSTRATA_ENABLE_CUDA=ON \
     -DSTRATA_GGML_DIR="$PWD/third_party/llama.cpp"
   cmake --build build --target strata
   uv venv .venv && uv pip install --python .venv/bin/python -r requirements.txt
   ```
3. Build `edge0-infer` (needs no GPU backend of its own for delegated models):
   ```bash
   cd ../edge0-infer
   cmake --preset cpu && cmake --build --preset cpu
   ```

### Windows (NVIDIA CUDA 13 or CPU / Vulkan)

Prerequisites: Windows 10 1903+, Visual Studio 2022 (or Build Tools) with C++ workload, CMake 3.24+, Ninja, `uv`, Git, plus CUDA 13 toolkit (`CUDA_PATH`) for `edge0-strata`.
- **x64**: Run inside **x64 Native Tools Command Prompt for VS 2022** (`vcvars64.bat`).
- **Arm64**: Requires MSVC ARM64 tools + Windows 11 SDK + LLVM `clang-cl` (`-DCMAKE_C_COMPILER=clang-cl -DCMAKE_CXX_COMPILER=clang-cl -DCMAKE_OSX_ARCHITECTURES=arm64`).
- **`edge0-strata` build**:
  ```bat
  cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release ^
    -DCMAKE_CUDA_COMPILER="%CUDA_PATH%\bin\nvcc.exe" -DCMAKE_CUDA_ARCHITECTURES=native ^
    -DSTRATA_ENABLE_CUDA=ON -DSTRATA_GGML_DIR="%CD%\third_party\llama.cpp"
  cmake --build build --target strata
  uv venv .venv
  uv pip install --python ".venv\Scripts\python.exe" -r requirements.txt
  ```
- **`edge0-infer` build**:
  ```powershell
  cmake --preset windows
  cmake --build --preset windows
  build\windows\bin\edge0-infer.exe info
  ```
- **Windows DLL gotcha**: `edge0-infer` prepends `%CUDA_PATH%\bin\x64` and `%CUDA_PATH%\bin` to `PATH` and checks for `cublas64_13.dll`. Missing CUDA or VC++ runtime DLLs exit silently with `0xC0000135`.
- **Windows Vulkan (`edge0-35b` native)**: Keep clone at a short path (e.g., `C:\src\edge0`) to avoid MSVC path-limit error `C1041` during shader generation; build with `cmake --preset windows-vulkan`.

### macOS (Apple Silicon Metal)

1. Unpack pinned `llama.cpp` into `edge0-strata/third_party/llama.cpp`.
2. Download Apple `metal-cpp_26.zip`, verify SHA-256 `4df3c078b9aadcb516212e9cb03004cbc5ce9a3e9c068fa3144d021db585a3a4`, and unpack to `edge0-strata/third_party/metal-cpp`.
3. Install `.venv` with `-r requirements.txt -r requirements-build.txt`, then build `build-metal/strata` using `-S metal -B build-metal`.
4. Build `edge0-infer` with `cmake --preset mac-metal && cmake --build --preset mac-metal`.
5. On macOS, `--device` accepts only `metal`, `--model-option ple-io` accepts only `direct`, and default context length is `32768`.

### Experimental AMD ROCm/HIP (`Edge0-145B Q3_K`)

- Tested on RX 7900 XTX (`gfx1100`, 24 GB) on Windows 11 (`tools\hip\build_windows.bat`) and Linux ROCm 7.2.4 (`-DSTRATA_ENABLE_HIP=ON -DSTRATA_PREFILL_MMQ=ON`).
- On Windows HIP, `edge0-infer` does not launch `strata.exe` automatically; start `serve\server.py --engine strata --config <file>` directly, set `STRATA_LATENT_FUSED=0`, `STRATA_LATENT_FUSED_DU=0`, `STRATA_LAT_FUSED_Q3K=0`, and use forward slashes `/` in `STRATA_LATENT_A` so `labels.bin` is resolved beside it.

## 3. Memory & Capacity Controls (`edge0-strata`)

Pass through `edge0-infer serve` using repeated `--strata-arg <flag> --strata-arg <value>` pairs (never `--flag=value`, and never override template-owned flags like `--kv`, `--pack`, or `--max-context` which uses `--context`):

| Flag / Option | Meaning | Default |
| :--- | :--- | :--- |
| `--vram-reserve-mib N` | VRAM left free for OS/desktop/other apps; engine sizes GPU expert cache from remaining VRAM. | `700` |
| `--expert-cache N\|auto` | Expert slots pinned in VRAM (`auto` fills remaining free VRAM). | `auto` (template) |
| `--kv-resident N` | KV cells kept in VRAM per QSA layer; excess streams from pinned host RAM to free VRAM for experts. | `0` |
| `--spec N` | MTP speculative decode verify window (~180 MiB verify buffers at `4`). | `4` |
| `--resident-budget-gib N` | Caps **host-RAM** expert cache (disjoint from GPU experts, auto-enables `--mmap-experts`, `--resident-cpu-experts`, `--resident-pin`). Does **not** cap total process RAM. Requires `--expert-profile`. | `0` (off) |
| `--resident-experts` | Enables disjoint GPU/RAM expert residency without duplicating VRAM experts in host RAM. Requires `--expert-profile`. | off |
| `--mmap-experts` | Stream uncached experts directly from SSD via memory-mapped pack file instead of pinning all in RAM. | off |
| `--model-option du=q8\|q4` | Choose Q8 or Q4 latent D/U projection weights (`edge0-infer` flag). | `q8` |
| `--model-option ple-io=direct\|ram` | Stream 51.2B FP8 PLE table from disk (`direct`) or lock into RAM (`ram`, requires `ulimit -l unlimited` on Linux). | `direct` |
| `--context N` | Context window size (`edge0-infer` flag). | `131072` (CUDA) / `32768` (Metal) |

## 4. Two NVIDIA GPUs (Linux, No NVLink/P2P Required)

Because `edge0-infer --device` selects only a single card, launch `edge0-strata/serve/server.py` directly with a custom server config JSON derived from `edge0-strata/edge0/models/edge0-145b.json`:

1. Add `"gpu": [0, 1]` to the config JSON (`CUDA_VISIBLE_DEVICES=0,1`).
2. Append to `"args"`:
   ```json
   "--peer-device", "1", "--peer-reserve-mib", "1024", "--peer-slots", "0"
   ```
3. Keep `STRATA_LATENT_U_GPU=1` enabled (do not disable it).
4. **Hard constraint**: Do **not** combine `--peer-device` with `--layer-split` or `--expert-cache-device1..3`.
5. Run:
   ```bash
   /path/to/edge0-strata/.venv/bin/python /path/to/edge0-strata/serve/server.py \
     --engine strata --config ./model-two-gpus.json
   ```

## 5. Vision (`strata-vision`)

1. Ensure `mmproj-BF16.gguf` is present in the model directory.
2. Build `strata-vision` against the same pinned `llama.cpp` checkout:
   ```bash
   cmake -S edge0-strata/tools/vision -B build-vision -DLLAMA_DIR=/path/to/llama.cpp
   cmake --build build-vision --target strata-vision
   ```
3. Add `"vision"` next to `"args"` in the model/server config JSON and append `"--vision"` to `"args"`:
   ```json
   "vision": {
     "exe": "/path/to/strata-vision",
     "mmproj": "./mmproj-BF16.gguf",
     "model": "./model-skeleton.gguf",
     "gpu": false
   }
   ```
4. Startup logs print `images on`. Send images with `/image` in chat or OpenAI `image_url` parts.
