# Agentic AI Hub Routing & Hybrid Runtime Guide: `video-shotcraft`

Companion governance file for [`SKILL.md`](./SKILL.md) (upstream `Vincentwei1021/video-shotcraft`, Apache-2.0).

## 1. Hybrid Installation Map

To keep the Master Hub workspace lightweight (`< 1 MB`) while preserving full
Remotion execution capability, `video-shotcraft` is installed in **Hybrid Mode**:

| Layer | Location | Contents |
| :--- | :--- | :--- |
| **Lightweight Hub Skill** (synced to `.agents/skills/` and `~/.gemini/config/skills/`) | `skills/video-shotcraft/` | Upstream `SKILL.md`, all 137 `references/` files (124 shot recipe cards across 10 categories + pipeline, aesthetic rules, beat sync, sound design, Freesound sourcing, workbench, JianYing & Upload-Post guides), reusable Remotion components (`assets/lib/`), scripts (`assets/scripts/`: `sfx-source.py`, `capture-template.mjs`, `test_sfx_source.py`), `publish/`, `LICENSE`, and `assets/audio/ATTRIBUTION.md`. |
| **Standalone Runtime Kit** (outside workspace) | `C:\Users\ASUS\video-shotcraft` (`~/video-shotcraft`) | Full Remotion runtime assets: `demos/` (all 124 card TSX implementations + `_fixtures/` + `_textures/`), runnable Ink Press `template/`, `workbench/` (CapCut-style Vite + Remotion Player browser editor on `http://localhost:5198`), `gallery/api/library.json`, `assets/audio/bgm/` (5 Mixkit BGM `.mp3` tracks), and `jianying-export/`. |

### Critical Runtime Rule (Upstream Rule #6)
When implementing any shot card from `references/shots/<category>/<card>.md`:
1. Resolve the card name and `style-key` against `C:\Users\ASUS\video-shotcraft\gallery\api\library.json`.
2. Read the exact reference TSX source from `C:\Users\ASUS\video-shotcraft\demos\...` (never re-invent timing/easing curves from the card name alone).
3. Copy needed helpers/components from `assets/lib/` (`PageCam`, `ClipCard`, `DigitRoll`, `FlashCut`, `Caption`, `FlatPanel`, `VerticalTicker`, `helpers/`) into the user's Remotion project.
4. Launch the post-delivery Motion Workbench from the standalone kit:
   ```powershell
   node "$env:USERPROFILE\video-shotcraft\workbench\scripts\open.mjs" <project-dir>
   ```

## 2. Zero-Overlap Routing (Choosing the Right Video Engine)

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| Remotion (React/TSX) cinematic product promo films built from **real webpage/app screenshots + 124 tuned shot recipe cards + Ink Press template + Motion Workbench (`:5198`) + Freesound SFX / beat sync** | **`video-shotcraft`** | Authoritative Remotion product-promo production suite with real page capture and visual post-delivery editor. |
| Pure HTML5 `<canvas>` (`renderAt(t)`) code videos without React/Remotion + reusable code-drawn asset kits + WebCodecs 4K export | `motlab` / `motlab-assets` | Use when you want zero-React canvas rendering and reusable brand asset kits. |
| HTML+GSAP Studio CLI video compositions (`npx hyperframes`) or timed talking-head beats | `hyperframes` | GSAP HTML composition runtime rather than Remotion React components. |
| Post-production of real recorded camera / talking-head footage (silence cuts, mistake cuts, Reels/Shorts 9:16) | `herk-edit-kit` | Footage-first post-production; `video-shotcraft` is screenshot/UI-capture promo production. |
| General motion-graphics art-direction critique & looksmaxxing (Mog Check G0-G5) | `motionmaxxing` | Complements `video-shotcraft`'s `references/aesthetic-rules.md` for visual quality audits. |
| 100% local offline studio with local TTS narration (Kokoro/Piper/Supertonic), PR/release videos, Manim math, X-ray, interactive HTML quizzes | `showtime` | Use when offline local voiceover narration or developer/data/math explainers are needed. |
| Visual timeline editor + `Motion.md` brand-film reverse-engineering + BYOK generative AI cloud gateway | `openmotion` | Use when reverse-engineering a reference film via `Motion.md` or mixing cloud AI video/music APIs. |
| Reference video style cloning + 6 artistic 2D engines (watercolor, anime-cel, crayon, pixel, paper-cutout, whiteboard) + Blender Cycles | `reelmimic` | Use for artistic 2D illustration animations or Blender 3D product renders. |
| Single-HTML aesthetic animation styles (341 curated prompts across 10 series, Oscar film looks, ink/weather) | `code-animation-prompts` | Use for stylized generative/editorial `window.renderAt(t)` visual pieces. |
| Word-anchored declarative SVML/SVS/SVRun viral UGC/ad factory (split-screen podcast, tierboard, multi-variant swaps) | `hypit` | Use for high-volume word-anchored UGC/ad variants. |
| Generative AI diffusion/video node graphs (Flux, Wan 2.1/2.2, LTX-Video) or character replacement | `comfyui` / `mocha` | Generative diffusion media vs `video-shotcraft`'s sharp deterministic code rendering. |

## 3. Windows & Hardware Operational Notes

- **Low-RAM / Low-Core Rendering Safety**: On laptops with ~8 GB RAM or low core counts, pass `--concurrency=1` to `npx remotion render` and `npx remotion still` to prevent Chromium worker OOM crashes.
- **No Unnecessary Heavy Installs**: Do not pre-install `node_modules` inside `C:\Users\ASUS\video-shotcraft\template` or `workbench` until a user actually builds/renders a video (Remotion downloads headless Chromium on first render).
- **JianYing (CapCut CN) on Windows**: `jianying-export/mac_draft.py` is verified on macOS JianYing Pro 11.2, while `windows_draft.py` is marked untested upstream; run `jianying-export/smoke_test.py` first before relying on Windows draft output.
- **Social Publishing Safety (`publish/upload_post.py`)**: Keep `UPLOAD_POST_API_KEY` and `UPLOAD_POST_USER` strictly in environment variables, always confirm caption/platforms and pass `--dry-run` first, and never re-run a timed-out publish (poll `--status <requestId>` instead).
- **Offline Verification Commands (Zero External Deps)**:
  ```powershell
  python -B -m unittest discover -s skills/video-shotcraft/assets/scripts -p "test_sfx_source.py"
  python -B -m unittest skills/video-shotcraft/publish/test_upload_post.py
  ```

## 4. License Separation Guardrail

1. **`video-shotcraft` code & documentation**: **Apache License 2.0** (`LICENSE`).
2. **Remotion rendering engine**: Governed by the separate **Remotion License** (`https://github.com/remotion-dev/remotion/blob/main/LICENSE.md`) - free for individuals and small companies (up to 3 employees); larger organizations require a commercial Remotion license.
3. **Audio assets**:
   - Freesound SFX: Retain each project's `audio-manifest.json` and `FREESOUND-CREDITS.md` (default CC0, or CC BY attribution when used).
   - Bundled Mixkit BGM (`assets/audio/bgm/`): Mixkit Stock Music Free License (see `assets/audio/ATTRIBUTION.md`; verify `bgm-tech-house.mp3` before commercial use).
4. **Demo Screenshots**: Replace bundled demonstration screenshots in `template/` and `demos/_textures/` with the user's own anonymized product screenshots before publishing.
