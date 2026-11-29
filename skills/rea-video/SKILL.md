---
name: rea-video
description: >-
  Forensic shot-by-shot video reverse-engineering and remake planning
  (JuneYaooo/rea-video, Apache-2.0). Determines for every shot whether it was
  filmed live (with 12 lighting setups and gear lists), AI-generated (with
  evidence and reverse-engineered prompts), avatar/lip-sync, 3D/animation,
  code/template-rendered (Remotion/HyperFrames), screen recording, or mixed
  media; extracts captions (SRT/ASS), styled overlays, stickers, separated
  voice/music/SFX stems, editing rhythm, real assets needed, and frame-by-frame
  magic trick / twist / climax reveals. Writes human report.html/PDF and the
  open layered VIDEO.md package for token-efficient agent reading, plus
  model-specific remake plans. Use whenever the user shares a reference video
  and asks how it was made, whether it is AI vs real footage, what assets/gear
  it used, how a magic trick or edit works, or how to reverse-engineer and
  remake it.
---

# rea-video: Video Production Forensics & `VIDEO.md` Breakdown (`rea-video`)

> **Upstream Source**: [`JuneYaooo/rea-video`](https://github.com/JuneYaooo/rea-video) (Apache-2.0 License, bundled in [`LICENSE`](./LICENSE) & [`NOTICE`](./NOTICE)).
> **Core Principle**: **Evidence over guesswork.** Every claim about whether a shot is live footage, AI-generated, 3D, or code-rendered must cite measured signals (frame cadence, sensor noise, AIGC/C2PA metadata, visual artifacts) or be marked **"to be confirmed"** with what is still missing.

---

## 1. Progressive Disclosure: English Guides & Upstream Forensic References

Load ONLY the reference file needed for your current stage:

| Stage / Need | English Guide (`docs-en/`) | Upstream Deep Reference (`references/`) |
| :--- | :--- | :--- |
| End-to-end install, decompose, visual review & remake workflow | [`docs-en/workflow.md`](./docs-en/workflow.md) | [`references/setup.md`](./references/setup.md) |
| Full CLI commands & flags (`decompose`, `survey`, `review`, `moments`, `plan`, `drive`, `compare`) | [`docs-en/cli.md`](./docs-en/cli.md) | [`references/memory.md`](./references/memory.md) |
| Reading & validating layered `VIDEO.md` + `video/` packages | [`docs-en/videomd.md`](./docs-en/videomd.md) | [`references/output-template.md`](./references/output-template.md) |
| 11 visual production classes, AI-edited live shots, & confusion matrix | [`docs-en/what-it-detects.md`](./docs-en/what-it-detects.md) / [`docs-en/decompose.md`](./docs-en/decompose.md) | [`references/taxonomy.md`](./references/taxonomy.md) |
| Visual review merge rules (`review` -> `apply-review`), platform re-encodes | [`docs-en/workflow.md`](./docs-en/workflow.md) (#4) | [`references/review.md`](./references/review.md) |
| Voice (human vs TTS), BGM (library vs AI Suno), BPM & SFX verification | [`docs-en/what-it-detects.md`](./docs-en/what-it-detects.md) | [`references/audio.md`](./references/audio.md) |
| Separating embedded real assets vs reference images for remake | [`docs-en/replicate.md`](./docs-en/replicate.md) | [`references/materials.md`](./references/materials.md) |
| Remake planning (`intent.yaml`, `plan`, `models`), code rebuilds & tools | [`docs-en/replicate.md`](./docs-en/replicate.md) / [`docs-en/capsule-cinema.md`](./docs-en/capsule-cinema.md) | [`references/remake.md`](./references/remake.md), [`references/remake-tools.md`](./references/remake-tools.md), [`references/code-render.md`](./references/code-render.md), [`references/diy.md`](./references/diy.md) |

---

## 2. Preflight & Zero-Dependency Local Helper (`scripts/videomd_helper.py`)

Before calling `rea-video`, run the bundled zero-dependency Python helper to verify local tools, pre-screen metadata via `ffprobe`, or read any `VIDEO.md` breakdown layer by layer:

```powershell
# 1. Check Python 3.10+, FFmpeg/FFprobe, rea-video CLI, Chrome/Edge, & VLM env flags
python -B skills/rea-video/scripts/videomd_helper.py preflight

# 2. Fast offline metadata forensics pre-screen (codecs, fps cadence, AIGC/C2PA/editor tags)
python -B skills/rea-video/scripts/videomd_helper.py probe path/to/ref.mp4 --json

# 3. Inspect a completed VIDEO.md breakdown package layer-by-layer (avoids 190k-token breakdown.json)
python -B skills/rea-video/scripts/videomd_helper.py inspect-videomd out/ref --layer map
python -B skills/rea-video/scripts/videomd_helper.py inspect-videomd out/ref --layer card
python -B skills/rea-video/scripts/videomd_helper.py inspect-videomd out/ref --layer timeline
python -B skills/rea-video/scripts/videomd_helper.py inspect-videomd out/ref --shot 001
```

### Installing the `rea-video` Python CLI (One-Time, Opt-In)
Requires **Python 3.10-3.14** and **FFmpeg**:
```powershell
# Core + OCR (recommended; uses rapidocr 3 on Python 3.13+, rapidocr-onnxruntime on <=3.12)
pip install "rea-video[ocr] @ git+https://github.com/JuneYaooo/rea-video"

# Optional: add local speech recognition (SenseVoice + speaker diarization)
pip install "rea-video[ocr,asr] @ git+https://github.com/JuneYaooo/rea-video"

# Set default report & CLI language to English (match user's language via --lang en|zh)
rea-video prefs lang en
```
Note: On first `decompose`, local CPU audio-separation weights download to `~/.cache/rea-video/models` (~67 MB UVR MDX-Net vocals/music + ~149 MB BandIt v2 SFX under CC BY-SA 4.0).

---

## 3. Standard Breakdown Workflow (Token-Efficient Layered Protocol)

1. **Check Remembered Preferences**:
   ```bash
   rea-video memory
   ```
2. **Decompose (Offline Free OR With Optional VLM)**:
   ```bash
   # Offline deterministic forensics (free; accurate on original files)
   rea-video decompose ref.mp4 -o out/ref --lang en

   # With optional VLM (recommended for recompressed TikTok/Douyin/WeChat downloads)
   # Set GEMINI_API_KEY or REA_VLM_BASE_URL + REA_VLM_API_KEY + REA_VLM_MODEL via --env-file
   rea-video --env-file .env decompose ref.mp4 -o out/ref --vlm --lang en

   # Compact verdict & low-confidence shot flags (verify the `VLM:` status line!)
   rea-video summary out/ref/breakdown.json
   ```
   - Add `--ocr-lang en|ja|ko` for single-language captions; `--asr-lang bn` for Bengali speech.
   - For magic tricks, plot twists, climaxes, or continuity goofs, run `rea-video moments out/ref` (produces frame-by-frame `M1.jpg`, slow-motion `M1_slow_*.mp4`, and `video/moments.md`).
3. **Read `VIDEO.md` Layer by Layer (NEVER Dump `breakdown.json`)**:
   - **Layer 1 (Card, ~few hundred tokens)**: `out/ref/VIDEO.md` frontmatter (`made_mix`, `confidence`, `readers`, `source.sha256`).
   - **Layer 2 (Overview + Map, ~1-2k tokens)**: `out/ref/VIDEO.md` body lists each topic file with its approximate token count.
   - **Layer 3 (Timeline, ~2-4k tokens)**: `out/ref/video/timeline.md` (1 line per shot; keys with `~` are inferred, keys without `~` are directly measured/visible).
   - **Layer 4 (Targeted Topics & Shots)**: Open ONLY the needed files (`video/cast.md`, `video/sound.md`, `video/rhythm.md`, `video/look.md`, `video/packaging.md`, `video/moments.md`, `video/remake.md`, or `video/shots/<id>.md`).
4. **Independent Visual Review (Mandatory When Agent Can View Images)**:
   ```bash
   rea-video review out/ref
   # Inspect storyboard.jpg, audio.png, & flagged shots/shot_XXX.jpg; write review_answers.json
   rea-video apply-review out/ref --by antigravity --lang en
   rea-video summary out/ref/breakdown.json
   ```
   - Never copy VLM labels blindly; recompressed platform videos strip noise clues, so visual review brings accuracy above 99%.
   - Export PDF report when requested: `rea-video pdf out/ref` (uses local Chrome/Edge or `REA_CHROME`).
5. **Remake Planning (Separate From Breakdown)**:
   - Write `out/ref/remake/intent.yaml` (`model`, `generate: ai|all`, `swaps`), check model rules with `rea-video models <id>`, run `rea-video plan out/ref`, and confirm the plan & call count with the user before any paid generation.

---

## 4. Zero-Overlap Routing & Downstream Hub Hand-Offs

`rea-video` is a **forensic analyzer and planner**, NOT a video renderer. Once `VIDEO.md` is ready, route execution cleanly to the matching hub specialist:

| Stage / Need | Primary Hub Skill | Why |
| :--- | :--- | :--- |
| Reverse-engineer a reference video (filmed vs AI vs 3D vs code vs screen recording, lighting/gear, stems, captions, magic reveals, `VIDEO.md` + remake plan) | **`rea-video`** | Only skill dedicated to shot-level production forensics and open `VIDEO.md` packages |
| Rebuild **code / motion-graphics** shots identified by `rea-video` | [`remocn`](../remocn/SKILL.md) / [`brief2mp4`](../brief2mp4/SKILL.md) / [`video-shotcraft`](../video-shotcraft/SKILL.md) | Feed `video/rhythm.md` & `video/packaging.md` into Remotion or HyperFrames |
| Rebuild **AI anime / narrative multi-shot** remakes | [`make-an-anime`](../make-an-anime/SKILL.md) | Uses MiniMax H3 Max / Seedance 2.5 US + GPT Image 2.6 with receipt caching |
| Fast lookalike UGC / talking-head viral cloning | [`hypit`](../hypit/SKILL.md) / [`motion-video-production`](../motion-video-production/SKILL.md) | Direct remake/cloning pipelines when forensic breakdown is not needed |
| Cut/assemble live footage, burn in extracted SRT/ASS captions, or remix stems | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) / [`herk-edit-kit`](../herk-edit-kit/SKILL.md) | Deterministic local FFmpeg editing |
| Watch YouTube/Loom/screen recordings for bug reproduction or tutorial notes | [`clipy`](../clipy/SKILL.md) (`AREC v1.4`) | Screen/tutorial context capture, not production forensics |

---

## 5. Security, Licensing & Ethics Guardrails

1. **Secrets & Paid APIs**: Never paste `GEMINI_API_KEY` or `REA_VLM_API_KEY` into chat, prompts, repos, or reports; never open `.env` files to echo secrets. Always run `rea-video remake-run --dry-run` and obtain explicit user approval before any billed VLM or Capsule Cinema generation call.
2. **Third-Party Optional Apps**: `references/chatcut.md` mentions an optional commercial sponsor app (ChatCut); never run remote `curl | sh` installers without explicit user inspection and consent.
3. **Copyright & Remake Ethics**: Use `rea-video` solely to analyze structure, pacing, lighting, and technique, then remake using original assets, licensed audio, and consented likenesses. Never repost third-party footage, music, or likenesses, and follow local AI-content disclosure rules.
4. **Attribution & Model Weights**: Core `rea-video` is **Apache-2.0** (`LICENSE` & `NOTICE` preserved). Optional BandIt v2 SFX separation weights downloaded on first use carry **CC BY-SA 4.0**.
