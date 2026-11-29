# Agentic AI Hub Routing & Runtime Guide: `still-to-film`

Companion governance file for [`SKILL.md`](./SKILL.md) (upstream `AustinZ21/cinematic-skills`, MIT License, see `LICENSE` & `NOTICE.md`).

## 1. Role in the Master Hub

`still-to-film` converts still images (photos or AI-generated concept art) into
real moving shots using a WebGL2 depth-parallax camera (`assets/depthshot.js`)
inside HyperFrames, in-frame living motion (water, energy pulses, alpha sprites,
starfields), optional headless Blender CG inserts / `footage-as-light`, film
finishing (`scripts/finish.py`), and automated visual/audio QA
(`scripts/flash_check.py`, `scripts/contact_sheet.py`).

Always pair with **`shot-director`** first to lock the beat grid, shot list,
camera moves, start/end frames, and holds before prepping plates.

## 2. Zero-Overlap Routing

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| Animate still images with 2.5D/WebGL2 depth parallax (`depthshot.js`), depth maps, in-frame water/energy/sprite motion, film finishing & flash QA | **`still-to-film`** | Authoritative still-image to cinematic film pipeline. |
| Plan shot lists, camera vocabulary (22 moves, 9 look-alike pairs), clocks, and cut review notes | `shot-director` | Mandatory upstream planning pair for `still-to-film`. |
| General HTML+GSAP Studio CLI (`npx hyperframes init/preview/render`), palettes, transitions, talking-head beats | `hyperframes` | Runtime engine underneath `still-to-film`'s `templates/depth-shot/`. |
| Remotion product promos from real webpage captures + 124 UI motion shot cards | `video-shotcraft` | `video-shotcraft` is for UI/SaaS product promos; `still-to-film` is for narrative/cinematic trailers and shorts from still artwork. |
| Pure HTML5 `<canvas>` brand explainers & reusable code-drawn asset kits | `motlab` / `motlab-assets` | Code-drawn vector/canvas animation rather than depth-displaced raster stills. |
| Local diffusion/vision workflows (e.g., running Depth Anything 3 or image generation on a GPU host) | `comfyui` | Can supply generated stills or remote GPU depth maps when local PyTorch/CUDA is unavailable. |
| 100% local offline developer videos, local TTS narration, Manim math, or interactive HTML quizzes | `showtime` | Use `showtime` for narrated explainers/dev recaps; `still-to-film` for music-led depth-parallax short films. |

## 3. Hardware & Dependency Matrix (Windows Non-GPU Awareness)

Check which scripts run on lightweight CPU machines vs GPU workstations before
executing:

| Script / Asset | Dependencies | Works on CPU-Only Windows Laptop? |
| :--- | :--- | :--- |
| `assets/depthshot.js` & `templates/depth-shot/` | Node.js 18+ & `npx hyperframes` (WebGL2 in Chromium) | Yes (lightweight procedural/2.5D depth camera) |
| `scripts/make_starfield.py`, `scripts/make_demo_plate.py` | Python 3.10+, `numpy`, `Pillow` | Yes (fast CPU execution) |
| `scripts/contact_sheet.py`, `scripts/finish.py` | Python 3.10+, `ffmpeg` / `ffprobe` on `PATH` | Yes |
| `scripts/flash_check.py`, `scripts/water_mask.py`, `scripts/energy_mask.py` | Python 3.10+, `numpy`, `scipy`, `Pillow`, `opencv-python` (`cv2`) | Yes once `opencv-python` is installed |
| `scripts/prep_plate.py` (`Swin2SR` 4x + `Depth Anything V2`) | `torch`, `transformers`, `opencv-python` | Very slow on CPU / 8 GB RAM; prefer an NVIDIA GPU host or ComfyUI `Depth Anything 3` workflow |
| `examples/blender/mothership.py` & `references/blender-route.md` | Blender 4.x / 5.x (Cycles) | GPU strongly recommended for Cycles renders |

## 4. License & Model-Weight Guardrail

- Skill scripts, `depthshot.js`, templates, and documentation: **MIT License** (`LICENSE` & `NOTICE.md`).
- **Runtime model weights caveat** (from `NOTICE.md`): Weights downloaded by `prep_plate.py` keep their own upstream licenses. In particular, **Depth Anything V2 Large carries a non-commercial license** (Apache-2.0 applies to Depth Anything V2 Small/Base/Metric variants depending on model card). Always check the exact Hugging Face model card before commercial film delivery.
- Borrowed or generated source stills must retain proper artist attribution and usage rights.
