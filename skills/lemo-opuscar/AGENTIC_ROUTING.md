# Lemo-Opuscar: Agentic AI Hub Routing, Windows Setup & License Guide

> **Upstream**: `Lemo-Opuscar by Lemomo (LemoLab)` ([`https://github.com/lemomo-ai/lemo-opuscar`](https://github.com/lemomo-ai/lemo-opuscar))
> **Hybrid Layout**: Lightweight official skill package in `skills/lemo-opuscar/` (`SKILL.md`, `scripts/setup.sh`, `scripts/lemo_helper.py`, `LICENSE`, `THIRD_PARTY_NOTICES.md`) + sparse shared studio library in `~/lemo-opuscar` (`DIRECTOR.md`, `TECHNIQUE.md`, `MY-STYLES.md`, `core/`, `tools/`, and all 99 `styles/*/STYLE.md` prompts) + persistent user custom styles in `~/lemo-my-styles/`.

---

## 1. Zero-Overlap Routing Within the Video & Animation Suite

Select **one** primary engine before writing scene code so workflows do not collide:

| User Goal / Request | Primary Hub Skill | Why / Boundary |
| :--- | :--- | :--- |
| Make a complete short film (1920x1080, 24/30fps) in one of **Lemo-Opuscar's 99 named film styles across 15 categories** (e.g., *Neon Tubes*, *Impasto Oil Painting*, *Ukiyo-e*, *Satellite Briefing*, *LiDAR Survey*, *Swiss Motion Graphics*, *Paper Pop-up Book*), or **customize/create a personal style** saved in `~/lemo-my-styles/` | **`lemo-opuscar`** | Official v2.0 LemoLab studio (`DIRECTOR.md` + `TECHNIQUE.md` + `MY-STYLES.md` + `~/lemo-opuscar` code renderer, Kokoro TTS, procedural music, & 99 style prompts) |
| Browse/combine 341 general multi-source code-animation style prompts (`A-G`, `M`, `K`, `Z`, `H`, `V`, `X`, `R`, `O` Oscar stills) with deterministic `window.renderAt(t)` | [`code-animation-prompts`](../code-animation-prompts/SKILL.md) | Broader multi-series style catalog outside Lemo-Opuscar's 99-style production pipeline |
| Produce a strict line-by-line brief-verified MP4 (`BRIEF.md -> SPEC.md -> REPORT.md`), cited documentary (`film.py` + Natural Earth maps), or 82-art-form Character Kit | [`brief2mp4`](../brief2mp4/SKILL.md) | Contract-verified HyperFrames/Three.js/Blender delivery + cited documentary Film Mode |
| Build a code-only HTML `<canvas>` product promo with interactive frame-by-frame visual markup (`selection.json`) and reusable brand asset kits | [`motlab`](../motlab/SKILL.md) + [`motlab-assets`](../motlab-assets/SKILL.md) | Interactive browser review viewer + consistent brand kit |
| Clone editing rhythm/BPM from a reference video into 6 pure-code 2D engines (`painted-animation`, `anime-cel`, `crayon-storybook`, `pixel-art`, `paper-cutout`, `whiteboard`) | [`reelmimic`](../reelmimic/SKILL.md) | Reference-video pacing extraction (`video-clone`) + Motion Score compiler |
| Build React/Remotion product demos, SaaS changelogs, or screen-capture promos | [`remocn`](../remocn/SKILL.md) / [`video-shotcraft`](../video-shotcraft/SKILL.md) | 900+ modular Remotion components / Ink Press real webpage captures |
| Create AI-generated anime multi-shot episodes via Fal.ai (GPT Image + MiniMax + ElevenLabs) | [`make-an-anime`](../make-an-anime/SKILL.md) | Cloud AI image/video/voice generation (Lemo-Opuscar is 100% code-rendered except 3 `✦` styles) |
| Edit, trim, caption, reframe, or mix existing user footage / talking-head videos | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) / [`herk-edit-kit`](../herk-edit-kit/SKILL.md) | Post-production of existing video files (not code-drawn short films) |
| Forensic reverse-engineering of how a reference video was made (`VIDEO.md`) | [`rea-video`](../rea-video/SKILL.md) | Shot-by-shot breakdown & remake planning |

---

## 2. Windows Execution Rules (Verified on Windows 11 + PowerShell 5.1)

1. **Always invoke `setup.sh` with Git Bash, NOT `C:\Windows\system32\bash.exe` (WSL)**:
   ```powershell
   & "C:\Program Files\Git\bin\sh.exe" "skills/lemo-opuscar/scripts/setup.sh"
   ```
2. **Verified OpenSSL TLS for Git on Windows** (if `schannel: SEC_E_UNTRUSTED_ROOT` appears; never disable `sslVerify`):
   ```powershell
   $env:GIT_CONFIG_COUNT = "1"
   $env:GIT_CONFIG_KEY_0 = "http.sslBackend"
   $env:GIT_CONFIG_VALUE_0 = "openssl"
   & "C:\Program Files\Git\bin\sh.exe" "skills/lemo-opuscar/scripts/setup.sh"
   ```
   Once cloned, `git -C ~/lemo-opuscar config http.sslBackend openssl` keeps future updates and `setup.sh demo <slug>` working automatically.
3. **Package Installation Tiers (On-Demand)**:
   - Core rendering (Node packages, Playwright headless Chromium shell, Python 3.12 `.venv` via `uv`):
     ```powershell
     & "C:\Program Files\Git\bin\sh.exe" "skills/lemo-opuscar/scripts/setup.sh" deps
     ```
   - Optional voice narration (Kokoro TTS ONNX; requires Python `< 3.14`, handled automatically by `uv venv --python 3.12`):
     ```powershell
     & "C:\Program Files\Git\bin\sh.exe" "skills/lemo-opuscar/scripts/setup.sh" deps voice
     ```
   - Optional procedural string/pluck audio (`numba`):
     ```powershell
     & "C:\Program Files\Git\bin\sh.exe" "skills/lemo-opuscar/scripts/setup.sh" deps music
     ```
   - Fetch a specific style's demo source (only after writing `TREATMENT.md`, or before treatment for Edit & Documentary styles):
     ```powershell
     & "C:\Program Files\Git\bin\sh.exe" "skills/lemo-opuscar/scripts/setup.sh" demo neon-tubes
     ```
4. **3 Styles Requiring an External Image Generator (`✦`)**:
   - `manga-panels` (Manga Panels), `text-flash-cuts` (Text Flash Cuts), and `comic-history` (Comic History Cartoon) require an image generator provided by the user. All other **96 styles** run 100% in code with zero image generation.

---

## 3. Local Zero-Dependency Helper CLI (`scripts/lemo_helper.py`)

Run before starting a Lemo-Opuscar film to verify local tools, browse/search all 99 styles in English/Chinese/slug, or locate custom styles in `~/lemo-my-styles/`:

```powershell
# Preflight check (Node 20+, FFmpeg 7+, uv, Python, Git Bash, ~/lemo-opuscar, ~/lemo-my-styles)
python -B skills/lemo-opuscar/scripts/lemo_helper.py preflight

# Search all 99 styles + custom styles (English, Chinese, slug, or category)
python -B skills/lemo-opuscar/scripts/lemo_helper.py search "neon"
python -B skills/lemo-opuscar/scripts/lemo_helper.py search "watercolor"
python -B skills/lemo-opuscar/scripts/lemo_helper.py search "lidar"

# List styles by category or filter styles requiring external image gen
python -B skills/lemo-opuscar/scripts/lemo_helper.py list --category "3D"
python -B skills/lemo-opuscar/scripts/lemo_helper.py list --image-gen-only

# Inspect exact STYLE.md path and demo status for a slug
python -B skills/lemo-opuscar/scripts/lemo_helper.py info neon-tubes
```

---

## 4. License & Commercial SaaS Boundary (CRITICAL)

Per upstream [`LICENSE`](./LICENSE) (v2.0.0, Copyright SecondFirst Pty Ltd trading as LemoLab):

- **Code (`core/`, `tools/`, `styleboard/`, `scripts/setup.sh`)**: **MIT License**.
- **Docs & Style Prompts (`SKILL.md`, `DIRECTOR.md`, `TECHNIQUE.md`, `MY-STYLES.md`, `styles/*/STYLE.md`)**: **CC BY-NC 4.0** + **Additional Film-Making Permission**:
  - **ALLOWED (Commercial & Client Films Included)**: You, your staff, contractors, and clients may read, follow, copy, and adapt the docs/style prompts to produce your own films (including paid/commercial and client films), and keep custom styles in `~/lemo-my-styles/`. **Finished films you produce are 100% yours.**
  - **NOT ALLOWED Without a Commercial License (`lemomo.studio@gmail.com`)**: Bundling, selling, or embedding the Lemo-Opuscar docs or 99 `STYLE.md` prompts (whole, partial, or adapted) inside a **commercial SaaS product or service** (such as `agentic-office-os`).
- **Excluded Third-Party Elements**: Do not reuse Anthropic's `Clawd` character, third-party trademarks/UIs, or the 6 demo voice tracks (Chalkboard, Circuit Board, Tabletop App Flythrough, Isometric People Scene, Scratchboard Long Take, Broadcast News Package). Always use Kokoro TTS (default) or your own licensed voiceover.
