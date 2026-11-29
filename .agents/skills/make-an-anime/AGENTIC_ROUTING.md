# Agentic AI Hub Routing & Windows Guardrails (`make-an-anime`)

> **Upstream Source**: [`makevoid/claude-make-an-anime`](https://github.com/makevoid/claude-make-an-anime) (MIT License, bundled in [`LICENSE`](./LICENSE)).
> **Hub Role Owners**: `multimedia-video-engineer` (primary builder), `ui-ux-designer` (style bible & visual direction), `qa-engineer` (playback & believable-motion review).

---

## 1. Zero-Overlap Routing Within the Agentic AI Hub

Use `make-an-anime` specifically for **AI-generated multi-shot anime scenes, pilots, and episodes** powered by **Fal.ai** (GPT Image 2.6 Sunburst sheets & keyframes, MiniMax H3 Max or explicitly requested Seedance 2.5 US takes with receipt caching, ElevenLabs Eleven v4 voices, Music v2.5, SFX v3, p5 overlays, and optional macOS Swift Core Image VFX).

| User Goal / Workload | Primary Hub Skill | Pair / Boundary Notes |
| :--- | :--- | :--- |
| Full AI-generated anime scene, pilot, or episode from a story (+ optional reference photos) with character/location sheets, lip-synced H3/Seedance takes, ElevenLabs voices/music/SFX, and p5 titles/subtitles | **`make-an-anime`** | Requires Fal.ai account (`FAL_AI_API_KEY`) + Ruby 3.2+, Bundler, FFmpeg, ImageMagick, Python 3, Node.js 22.12+ |
| 100% local code-rendered 2D anime/cel-shaded or talking-character animations with **zero paid video APIs** | [`brief2mp4`](../brief2mp4/SKILL.md) (Character Kit `cel-shaded` / 82 Art Forms) or [`reelmimic`](../reelmimic/SKILL.md) (`anime-cel`) | Use when the user wants zero paid API cost and deterministic code-drawn 2D animation |
| Local / self-hosted node-graph image & video generation (Flux, Wan 2.1/2.2, LTX-Video, ACE-Step) or character replacement | [`comfyui`](../comfyui/SKILL.md) / [`mocha`](../mocha/SKILL.md) | Self-hosted GPU pipelines rather than Fal.ai managed queue |
| Tool-agnostic camera moves, shot lists, and continuity direction | [`shot-director`](../shot-director/SKILL.md) | Pairs well when writing `camera:` directions in `make-an-anime` prompts |
| Remotion/HyperFrames product promos, changelogs, or 7-stage reference-matched motion graphics | [`remocn`](../remocn/SKILL.md) / [`video-shotcraft`](../video-shotcraft/SKILL.md) / [`motion-video-production`](../motion-video-production/SKILL.md) | Motion graphics & UI promos, not narrative anime production |
| Post-production editing on existing footage (cuts, silence removal, loudness, karaoke subtitles) | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) / [`herk-edit-kit`](../herk-edit-kit/SKILL.md) | General local FFmpeg editing |
| Visual reference picking for poses, anime outfits, lighting, and expressions | [`posewear`](../posewear/SKILL.md) | Optional visual reference aid during pre-production |

---

## 2. Mandatory Financial, Privacy & Credential Guardrails

1. **Zero Paid Calls Before Explicit User Approval**:
   - Always draft `docs/PLAN.md` first (cast, style bible, voice casting, shot list, exact paid call count & estimated Fal cost) and wait for explicit user approval (`plan:approve`) before running ANY Fal upload or generation task.
   - Because Fal calls are cached by exact input receipts, `FORCE=1` with an unchanged prompt replays the cached receipt at zero charge; only modify prompts when a genuine retake is required.
2. **Strict `FAL_AI_API_KEY` Secret Hygiene**:
   - NEVER ask the user to paste `FAL_AI_API_KEY` into chat, NEVER hardcode it in scripts/YAML/prompts, and NEVER log or print its value.
   - Read [`references/credentials.md`](./references/credentials.md): configure via secure plugin secret storage (`FAL_AI_API_KEY_PLUGIN`) or terminal environment variable (`$env:FAL_AI_API_KEY` in PowerShell / `export FAL_AI_API_KEY=...` in bash).
3. **Real-Person Reference Photo Consent**:
   - Only use reference photos of real people when the user confirms consent. Original fictional characters require zero photos and are designed purely from text.
4. **Provider Defaults**:
   - Default video model: **MiniMax H3 Max at 768P**.
   - Use **Seedance 2.5 US at 480p** only when the user explicitly requests Seedance (read [`references/seedance.md`](./references/seedance.md); minimum 4s duration, optional 1080p draft completion is a separate paid call).

---

## 3. Windows & Cross-Platform Preflight Guide

Before initializing a project or calling `ruby skills/make-an-anime/scripts/mv.rb`, run the zero-dependency Python preflight checker first (works even before Ruby is installed):

```powershell
python -B skills/make-an-anime/scripts/preflight_check.py
python -B skills/make-an-anime/scripts/preflight_check.py --project ./my-anime --json
```

### Windows Prerequisite Installation (when missing)
- **Ruby 3.2+ & Bundler**: `winget install -e --id RubyInstallerTeam.RubyWithDevKit.3.3` (then open a new terminal and verify `ruby -v` & `bundle -v`).
- **ImageMagick**: `winget install -e --id ImageMagick.ImageMagick` (verify `magick -version`).
- **FFmpeg, Node.js 22.12+, Python 3**: Already checked automatically by `preflight_check.py` (Python tools need `numpy>=2.0,<3` and `Pillow>=11,<13` inside the project's venv).
- **Swift Core Image VFX (`vfx:render`)**: Optional and **macOS 14+ only** (`Swift 5.9+`). On Windows or Linux, finish scenes cleanly using `gen:overlay` (p5 titles/subtitles/lighting) + `sfx:mix` without calling `vfx:build` / `vfx:render`, and note that the macOS Swift VFX pass was skipped.
