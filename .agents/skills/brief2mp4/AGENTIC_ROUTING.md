# Agentic AI Hub Routing & Windows Operational Notes (`brief2mp4`)

> **Upstream**: [`qualixar/brief2mp4`](https://github.com/qualixar/brief2mp4) v0.8.0 (MIT License, bundled in [`LICENSE`](./LICENSE)).
> **Hub Role Owners**: `multimedia-video-engineer` (primary builder), `ui-ux-designer` (visual/art-form direction), `qa-engineer` (delivery & evidence gate verification).

---

## 1. Zero-Overlap Routing Matrix

Pick **one primary video engine** per project before writing scene code. Use `brief2mp4` when the core requirement matches the top row below, and pair or hand off when another hub skill is a tighter fit:

| User Goal / Workload | Primary Hub Skill | Pair / Hand-off Notes |
| :--- | :--- | :--- |
| Brief-to-MP4 contract (`BRIEF.md` -> `SPEC.md` -> `final.mp4` + line-by-line `REPORT.md` evidence), 82 named art forms (`art_route.py`), Film Mode source-cited documentaries (`film.py`), talking/walking 6-skin characters (`character_project.py`), or 6 tested Blender motion recipes | **`brief2mp4`** | Uses HyperFrames as its composition spine and FFmpeg for finishing + `check_delivery.sh` (`RESULT: INCOMPLETE` on unmeasured checks) |
| Deeper HyperFrames component registry, palettes, transitions, or talking-head video-beats | [`hyperframes`](../hyperframes/SKILL.md) | Complements `brief2mp4` directly in the same HyperFrames project |
| Reference-video matching with OpenCV analyzer (`ref-analyze.py`), Remotion `carry` probe / `wordcut`, & browser timeline editor `edit.json` | [`motion-video-production`](../motion-video-production/SKILL.md) | Use when matching a supplied reference MP4 on a 7-stage Remotion/HyperFrames harness |
| SaaS / web product promo from real live-page screenshots & 124 Remotion shot cards (Ink Press) | [`video-shotcraft`](../video-shotcraft/SKILL.md) | Best for real-UI screenshot promos |
| Editing existing camera/talking-head footage (lossless cut, silence/mistake removal, multicam, karaoke captions, loudness) | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) / [`herk-edit-kit`](../herk-edit-kit/SKILL.md) | Zero external ArtCraft binaries required; works directly on local FFmpeg |
| Writing the Instagram Reel hook (26 formulas), beat sheet, and feed-linted caption before rendering | [`instagram-agent`](../instagram-agent/SKILL.md) | Hand off finished Reel script & timing from `instagram-agent` into `brief2mp4` vertical Short route (1080x1920) |
| Commercial-safe local voiceover / zero-shot voice cloning in 23 languages (incl. Indonesian & Malay) | [`audio8-tts`](../audio8-tts/SKILL.md) | Apache-2.0 (`0.6B Realistic Air`) alternative to optional non-commercial F5-TTS |
| Animating still plates with WebGL2 depth-parallax or writing tool-agnostic camera direction | [`still-to-film`](../still-to-film/SKILL.md) / [`shot-director`](../shot-director/SKILL.md) | Pair `shot-director` camera vocabulary inside `brief2mp4` `BRIEF.md` / `SPEC.md` |
| Dedicated code-canvas viewer (`selection.json`), SVML multi-variant UGC, local Kokoro dev videos, or Motion.md Studio | [`motlab`](../motlab/SKILL.md) / [`hypit`](../hypit/SKILL.md) / [`showtime`](../showtime/SKILL.md) / [`openmotion`](../openmotion/SKILL.md) | Use only when those specific engines or workflows are requested |

---

## 2. Windows Execution & Environment Guardrails

1. **Use Git Bash Explicitly on Windows**:
   - On Windows, plain `bash` may invoke WSL (`C:\Windows\system32\bash.exe`) instead of Git Bash. Always run `.sh` scripts via Git Bash:
     ```powershell
     & "C:\Program Files\Git\bin\bash.exe" skills/brief2mp4/scripts/doctor.sh
     & "C:\Program Files\Git\bin\bash.exe" skills/brief2mp4/scripts/check_delivery.sh final.mp4 --seconds 15
     ```
   - Pass forward-slash paths inside Git Bash.
2. **Run Python With `-B` (`python -B`)**:
   - Prevents Python from writing `__pycache__/` inside `skills/brief2mp4/scripts/`.
   - Core stdlib Python scripts (`art_route.py`, `film.py`, `check_clutter.py`, `character_project.py`, `lipsync.py`, `make_map.py`, `sfx_synth.py`, `bounds.py`) run cleanly on Python 3.10 through 3.14. Only the optional **3D Pack** (`3d/install_3d.ps1`) requires Python 3.12 or 3.13 (and optional Blender 4.2+ for photoreal/recipe renders).
3. **Optional Packs Are Opt-In Only**:
   - Do **not** run `3d/install_3d.ps1` or `edit/install_edit.ps1` unless the user explicitly asks to install the 3D pack (CadQuery/Jolt/trimesh venv) or the ArtCraft edit pack binaries. Without them, `brief2mp4` falls back cleanly to Three.js and local FFmpeg.
4. **Commercial License & Attribution Hygiene**:
   - Core `brief2mp4` is **MIT**.
   - Film mode archive pictures & music (CC BY) require keeping the auto-generated `ATTRIBUTION.md` credits.
   - Optional third-party models have stricter terms: **F5-TTS** & **MusicGen** (non-commercial only), **TRELLIS** GLB export (non-commercial research components), **Hunyuan3D-2** (excludes EU, UK, and South Korea). Prefer user-recorded voice or `audio8-tts` (`0.6B Realistic Air`, Apache-2.0) for commercial voiceovers.
5. **Client Deliverable Professionalism**:
   - Omit promotional GitHub star prompts from client-facing chats and deliverables unless the user asks for upstream repo links.
   - Enforce Anti-Slop Rule R-02 (zero em dashes) across generated `SPEC.md`, `REPORT.md`, and on-screen copy unless the user's brief explicitly includes them verbatim.
