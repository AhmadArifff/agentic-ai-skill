# ComfyUI Installation, Model Paths & Startup Operations (v0.46.0)

Reference distilled from `Comfy-Org/ComfyUI` v0.46.0 (`docs/installation.md`, `extra_model_paths.yaml.example`, and `comfy/cli_args.py`).

## 1. Installation Options

| Path | Best For | Command / Source |
| :--- | :--- | :--- |
| **Comfy Desktop** (Recommended) | Standard local Windows / macOS setup with bundled ComfyUI-Manager | Download installer from `https://www.comfy.org/download` |
| **Windows Portable** | Isolated folder without system Python setup | Download `ComfyUI_windows_portable_nvidia.7z`, `_amd.7z`, `_intel.7z`, or legacy `_nvidia_cu126.7z` (GTX 10-series) from GitHub Releases |
| **Comfy CLI** | Scripting, CI, terminal-first installs | `pip install comfy-cli && comfy install` |
| **Comfy Cloud / Developer Platform** | No local GPU, or auto-scaling production API endpoints | `https://www.comfy.org/cloud` / `https://www.comfy.org/platform` |
| **Manual Python Install** | Full control over Python (3.13 recommended) & PyTorch version | `git clone https://github.com/Comfy-Org/ComfyUI.git`, install hardware PyTorch, then `pip install -r requirements.txt` |

### Hardware PyTorch Commands (Manual Install)
- **NVIDIA (20-series+, cu130+)**:
  ```bash
  pip install torch torchvision torchaudio --extra-index-url https://download.pytorch.org/whl/cu130
  ```
- **AMD Linux (ROCm 7.2)**:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/rocm7.2
  ```
- **AMD Windows 11 (ROCm 10.0, Python 3.13 x64, no separate HIP SDK needed)**:
  ```bat
  pip install --index-url https://stable.repo.amd.com/rocm/whl-next/ "torch[device-all]==2.13.0+rocm10.0.0" "torchvision[device-all]==0.28.0+rocm10.0.0" "torchaudio==2.11.0.2+rocm10.0.0"
  ```
  (Optional: replace `device-all` with GPU-specific extra like `device-gfx1100` for RX 7900 XT/XTX or `device-gfx1201` for RX 9070 XT.)
- **Intel Arc (Windows & Linux XPU)**:
  ```bash
  pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/xpu
  ```
- **Apple Silicon (M1-M4 macOS)**: Install latest PyTorch nightly with MPS, then `pip install -r requirements.txt`.

### ComfyUI-Manager v4 (Manual / Portable Installs)
Comfy Desktop bundles ComfyUI-Manager automatically. For manual or portable installs:
```bash
pip install -r manager_requirements.txt
python main.py --enable-manager
```
Use `--disable-manager-ui` alongside `--enable-manager` on managed/headless servers to disable the UI endpoints while keeping background tasks active.

## 2. Canonical `extra_model_paths.yaml` Keys

Rename `extra_model_paths.yaml.example` to `extra_model_paths.yaml` (or pass `--extra-model-paths-config <path>`) to share a central model library across installs without duplicating gigabytes of weights:

```yaml
comfyui:
  base_path: D:/ai-models/comfyui/
  is_default: true
  checkpoints: models/checkpoints/
  diffusion_models: |
    models/unet/
    models/diffusion_models/
  text_encoders: |
    models/text_encoders/
    models/clip/
  vae: models/vae/
  loras: models/loras/
  controlnet: |
    models/controlnet/
    models/t2i_adapter/
  upscale_models: models/upscale_models/
  clip_vision: models/clip_vision/
```

Other supported keys in `v0.46.0`: `configs`, `style_models`, `embeddings`, `diffusers`, `vae_approx`, `gligen`, `latent_upscale_models`, `custom_nodes`, `datasets`, `hypernetworks`, `photomaker`, `classifiers`, `model_patches`, `audio_encoders`, `background_removal`, `frame_interpolation`, `geometry_estimation`, `optical_flow`, `detection`.

## 3. Essential Startup Flags (v0.46.0)

Remember upstream's rule: **start with zero tuning flags** and add flags only for explicit operational needs below.

| Flag | Purpose |
| :--- | :--- |
| `--listen 127.0.0.1 --port 8188` | Bind host and port (keep loopback unless behind authenticated TLS reverse proxy). |
| `--tls-keyfile <key> --tls-certfile <cert>` | Enable native HTTPS (`https://...`). |
| `--enable-cors-header <ORIGIN>` | Allow browser frontends from an explicit origin (avoid wildcard `*` in production). |
| `--offline` | Strict CSP blocking frontend internet calls AND disables paid partner API nodes. |
| `--disable-partner-nodes` | Disables paid partner API nodes while keeping normal frontend access. |
| `--base-directory <dir>` | Relocate `models`, `custom_nodes`, `input`, `output`, `temp`, and `user` folders. |
| `--extra-model-paths-config <yaml>` | Load one or more external model path YAML configs. |
| `--disable-all-custom-nodes` | Clean troubleshooting mode isolating core ComfyUI from third-party nodes. |
| `--whitelist-custom-nodes <dir...>` | Re-enable specific custom node folders while `--disable-all-custom-nodes` is active. |
| `--preview-method auto\|taesd\|latent2rgb\|none` | Live sampler previews (`taesd` uses decoders in `models/vae_approx/`). |
| `--cache-ram [active_gb] [inactive_gb]` | Default RAM-pressure cache thresholds (use `--cache-none` to minimize memory). |
| `--fast-disk` | Favor fast NVMe disk-backed dynamic loading/offload over unpinned RAM. |
| `--force-output-rerun` | Re-run output nodes even when cached (for multi-tenant API servers clearing outputs). |
| `--disable-metadata` | Strip embedded prompt/workflow JSON from generated media files. |
| `--enable-assets` / `--enable-asset-hashing` | Enable the ComfyUI assets DB/API routes and optional blake3 hashing. |
| `--debug-hang` | Dump stack traces on `Ctrl-C` when diagnosing stuck custom nodes. |
