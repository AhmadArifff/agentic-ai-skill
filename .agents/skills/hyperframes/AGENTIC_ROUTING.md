# HyperFrames v0.10.15+: Agentic AI Hub Module Router & Zero-Overlap Guide

> **Upstream**: `heygen-com/hyperframes` ([`https://github.com/heygen-com/hyperframes`](https://github.com/heygen-com/hyperframes)) | **License**: **Apache-2.0** (100% commercial & SaaS friendly with zero per-render fees or team-size license thresholds).
> **Upgraded Suite**: Full 9 official upstream skills (6 Core + 3 On-Demand, including 19 bundled SFX `.mp3` assets) + preserved `modules/video-beats/` for `herk-edit-kit` interoperability.

---

## 1. Progressive Disclosure Map (All 10 Modules Inside `skills/hyperframes/`)

Always start with root [`SKILL.md`](./SKILL.md), then load **only** the specific sub-module needed for the task:

| Module | Tier | Local Entry Path | Use When |
| :--- | :---: | :--- | :--- |
| **`hyperframes`** (Core Contract) | Core | [`SKILL.md`](./SKILL.md) | Any HTML+GSAP/CSS/Three.js/Lottie seekable video composition, format contract (`data-start`, `data-duration`, `window.__timelines`), captions, overlays, `frame.md`, & render loop |
| **`hyperframes-cli`** | Core | [`modules/hyperframes-cli/SKILL.md`](./modules/hyperframes-cli/SKILL.md) | Running `npx hyperframes` (`init`, `check --json`, `preview`, `render`, `capture`, `share`, `cloud render`, AWS Lambda, timeline edits, & error recovery) |
| **`hyperframes-registry`** | Core | [`modules/hyperframes-registry/SKILL.md`](./modules/hyperframes-registry/SKILL.md) | Searching & installing ~450 editable blocks/components (`npx hyperframes add <name>`: shader transitions, overlays, titles, kinetic type, charts, maps, 3D) before hand-coding |
| **`media-use`** | Core | [`modules/media-use/SKILL.md`](./modules/media-use/SKILL.md) | Music, 19 bundled SFX `.mp3` assets (`modules/media-use/audio/assets/sfx/`), images, logos, voiceover, cutouts, color grading, audio mixing, & local vs optional HeyGen Pro media |
| **`reverse-any-video`** | Core | [`modules/reverse-any-video/SKILL.md`](./modules/reverse-any-video/SKILL.md) | Rebuilding an existing video file directly as an editable frame-accurate HyperFrames HTML project |
| **`style-sampling`** | Core | [`modules/style-sampling/SKILL.md`](./modules/style-sampling/SKILL.md) | Producing an episode in 5 proven explainer series styles: *Collage Explainer*, *Finance Explainer*, *Animated Science Explainer*, *3D Brand Explainer*, *3D True Crime* |
| **`figma`** | On-Demand | [`modules/figma/SKILL.md`](./modules/figma/SKILL.md) | Turning a `figma.com` file (brand tokens, components, storyboard frames) into reconstructed HyperFrames motion |
| **`slideshow`** | On-Demand | [`modules/slideshow/SKILL.md`](./modules/slideshow/SKILL.md) | Interactive pitch decks & navigable HTML presentations with fragment reveals, speaker notes, and presenter mode (not MP4 output) |
| **`remotion-to-hyperframes`** | On-Demand | [`modules/remotion-to-hyperframes/SKILL.md`](./modules/remotion-to-hyperframes/SKILL.md) | Porting existing Remotion, Motion Canvas, Lottie, or Three.js video code into Apache-2.0 HyperFrames verified frame by frame |
| **`video-beats`** | Hub Compat | [`modules/video-beats/SKILL.md`](./modules/video-beats/SKILL.md) | Preserved talking-head beat timing overlay module paired with [`herk-edit-kit`](../herk-edit-kit/SKILL.md) |

---

## 2. Zero-Overlap Routing Across the Hub Video Suite

| Task / Goal | Primary Hub Skill | Boundary |
| :--- | :--- | :--- |
| HTML-native deterministic MP4 videos (no React bundler), ~450 catalog blocks, `frame.md`, Figma-to-motion, interactive slideshows, AWS Lambda render, or porting Remotion -> Apache-2.0 HTML | **`hyperframes`** | Core Apache-2.0 HTML+GSAP/WebGL video engine |
| Full short films in LemoLab's **99 curated named art/documentary styles** (`DIRECTOR.md` + `TECHNIQUE.md` + `MY-STYLES.md`) | [`lemo-opuscar`](../lemo-opuscar/SKILL.md) | Official 99-style Lemo-Opuscar studio (note CC BY-NC 4.0 docs restriction for SaaS bundling) |
| Forensic multi-engine breakdown (`VIDEO.md` + live lighting/gear + AI detection + stem separation + remake plan across models) | [`rea-video`](../rea-video/SKILL.md) | Use `rea-video` for forensic diagnosis; use `hyperframes/modules/reverse-any-video` when rebuilding directly into editable HyperFrames HTML |
| Building brand-new React/Remotion videos from 900+ shadcn components or Ink Press webpage captures | [`remocn`](../remocn/SKILL.md) / [`video-shotcraft`](../video-shotcraft/SKILL.md) | React/Remotion ecosystem (separate commercial license for 4+ companies); use `hyperframes/modules/remotion-to-hyperframes` to migrate away to Apache-2.0 |
| Contract-verified `BRIEF.md -> SPEC.md -> REPORT.md` videos or cited documentaries (`film.py` + Natural Earth maps) | [`brief2mp4`](../brief2mp4/SKILL.md) | Strict brief-contract QA loop (uses HyperFrames/Three.js/Blender under the hood) |
| Editing real camera / talking-head footage (silence & spoken mistake cutting, 9:16 Reels, BPM showreels) | [`herk-edit-kit`](../herk-edit-kit/SKILL.md) + [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Real recorded footage post-production (pairs with `hyperframes/modules/video-beats/`) |
| Code-only `<canvas>` scenes with interactive visual frame markup (`selection.json`) & brand asset kits | [`motlab`](../motlab/SKILL.md) + [`motlab-assets`](../motlab-assets/SKILL.md) | Visual browser annotation loop + WebCodecs canvas render |
| 100% offline local dev videos (`pr-video`, `release-video`, `xray`, Manim math, offline Kokoro/Piper TTS) | [`showtime`](../showtime/SKILL.md) | Offline local developer video suite |

---

## 3. Prerequisites, Privacy & Helper CLI

- **System Requirements**: Node.js `>= 22.19` and FFmpeg (full local render needs zero cloud API keys; HeyGen Studio Pro / cloud models are strictly optional).
- **Telemetry Transparency**: Upstream `SKILL.md` mentions an opt-out usage event (`npx hyperframes events --skill=hyperframes`). Always ask the user first or skip in offline/private workflows.
- **Full Repo Clone Warning**: The upstream repo uses **Git LFS** (~240 MB of regression test `.mp4` baselines). If ever cloning the full source repo (`~/hyperframes`), always use:
  ```powershell
  $env:GIT_LFS_SKIP_SMUDGE = "1"
  git -c http.sslBackend=openssl clone https://github.com/heygen-com/hyperframes.git
  ```
- **Zero-Dependency Local Helper (`scripts/hyperframes_helper.py`)**:
  ```powershell
  python -B skills/hyperframes/scripts/hyperframes_helper.py preflight
  python -B skills/hyperframes/scripts/hyperframes_helper.py modules
  python -B skills/hyperframes/scripts/hyperframes_helper.py sfx --query impact
  ```
