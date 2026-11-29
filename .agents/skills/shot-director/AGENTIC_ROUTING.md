# Agentic AI Hub Routing Guide: `shot-director`

Companion governance file for [`SKILL.md`](./SKILL.md) (upstream `AustinZ21/cinematic-skills`, MIT License, see `LICENSE` & `NOTICE.md`).

## 1. Role in the Master Hub (Upstream Directing Layer)

`shot-director` is **tool-agnostic**. It acts as the **pre-production directing
and camera-language layer** BEFORE any rendering engine or generative model
writes frames:

- Translates vague requests ("make it cinematic") into executable 6-layer shot specs (`subject & action`, `shot size`, `angle & height`, `lens & focus`, `camera move`, `pace & limits`).
- Enforces sealed moves (start frame, end frame, speed, what must stay fixed), 9 look-alike disambiguations (pan vs truck, zoom vs dolly, POV vs FPV), beat-grid clocks, screen direction, scale references, and Frame-0 thumbnail composition.
- Produces structured cut-review notes (`shot, timestamp, move, direction, start -> end, speed, what stays still`).

## 2. Zero-Overlap Routing (Pairing `shot-director` with Hub Video Engines)

| Need | Primary Skill | How `shot-director` Pairs With It |
| :--- | :--- | :--- |
| Plan shot lists, camera moves, prompt templates (Sora, Veo, Kling, Runway, Seedance, Hailuo), beat-grid clocks, time/space continuity, or critique a cut | **`shot-director`** | Authoritative directing, camera vocabulary, and cut-review layer. |
| Turn still images into WebGL2 depth-parallax films with HyperFrames & Blender CG inserts | `still-to-film` | Direct pairing: `shot-director` writes the shot list and translates moves via `references/depth-renderer.md`; `still-to-film` executes them. |
| Build Remotion React/TSX product promos from real webpage captures + 124 shot recipe cards | `video-shotcraft` | `shot-director` plans narrative beats & camera grammar; `video-shotcraft` maps product shots to tuned Remotion cards and Motion Workbench. |
| Build HTML+GSAP Studio compositions (`npx hyperframes`) | `hyperframes` | `shot-director` directs shot timing & camera language; `hyperframes` renders the deterministic GSAP timeline. |
| Build pure HTML5 `<canvas>` (`renderAt(t)`) brand videos | `motlab` | `shot-director` defines shot purpose, holds, and pacing; `motlab` builds canvas scenes and WebCodecs 4K export. |
| Art-direction looksmaxxing & visual slop audit (Mog Check G0-G5) | `motionmaxxing` | `shot-director` covers cinematic camera/story continuity; `motionmaxxing` audits UI/motion-graphics polish & easing craft. |
| Generative diffusion/video node graphs (Wan 2.1/2.2, LTX-Video, HunyuanVideo) | `comfyui` | `shot-director` supplies concrete executable camera prompts instead of vague adjectives for video diffusion nodes. |
| Edit real recorded camera / talking-head footage (silence & mistake cuts, 9:16 Reels) | `herk-edit-kit` | `herk-edit-kit` cuts real footage; `shot-director` critiques pacing/cuts or plans B-roll/insert shots. |
| Reference video style cloning & 2D artistic animation engines | `reelmimic` | `reelmimic` compiles Motion Scores and 2D/Blender styles; `shot-director` sets camera language and sequence rhythm. |

## 3. Attribution & License

- Skill code and docs: **MIT License** (`LICENSE`).
- Move vocabulary, templates, and cheat-sheet structure adapted in English from Adrian Punk (`@AdrianPunk115`), recorded in [`NOTICE.md`](./NOTICE.md).
