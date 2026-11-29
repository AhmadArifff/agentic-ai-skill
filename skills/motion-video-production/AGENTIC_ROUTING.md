# Agentic AI Hub Routing & Operational Guide: `motion-video-production`

Companion governance file for [`SKILL.md`](./SKILL.md) (upstream `unclejobs-ai/motion-video-skill`, MIT License, see `LICENSE` & `NOTICE.md`).

## 1. Role in the Master Hub (7-Stage Gated Production & Carry Continuity)

`motion-video-production` provides a strict **7-stage exit-code gated pipeline**
(`harness/gate.py` -> `ref`, `story`, `character`, `keyframes`, `clips`,
`audio`, `edit`, `final`) for 15-90 second motion graphics, brand promos, and
consistent character videos, paired with:

- **Pre-render `carry` continuity probe** (`engines/remotion/pipeline/probe.mjs`): verifies numerically that an on-screen visual element survives across scene cuts rather than hard-jumping.
- **`wordcut` graphic match-cut template** (`engines/remotion/productions/wordcut/`): enforces `<= 0.5 px` anchor drift (`drift.mjs`), Frame-0 medium-shot checks (`frame0.mjs`), and per-scene shallow depth-of-field focus checks (`focus.mjs`).
- **Dual bundled engines** (`engines/remotion/` and `engines/hyperframes/`, pinned `package.json` without `node_modules`).
- **Zero-dependency browser timeline editor** (`timeline/serve.mjs`, `apply.mjs`, `build.mjs`): edits the exact same `edit.json` used by the agent and builds `out/final.mp4` via Node stdlib + FFmpeg.
- **Unified verification table** (`scripts/verify.sh` -> `qa/VERIFY.md`) separating machine-measured `PASS/FAIL` metrics from explicit human-eye `LOOK` rows, plus **29 known failure modes** (`references/gotchas.md`).

## 2. Zero-Overlap Routing (Choosing the Right Video Skill)

| Need | Primary Skill | Boundary / Relationship |
| :--- | :--- | :--- |
| 15-90s gated character/promo/motion-graphics production with strict `gate.py` stage gates, character-consistency sheets, Remotion `carry` probe, `wordcut` graphic match cuts, OpenCV reference targets, or shared `edit.json` browser timeline | **`motion-video-production`** | Authoritative stage-gated motion & character video production harness. |
| Remotion product promo films built from **real webpage/app captures + 124 tuned UI shot recipe cards + Ink Press template + Motion Workbench (`:5198`)** | `video-shotcraft` | Choose `video-shotcraft` for real-UI SaaS product promos; choose `motion-video-production` for gated character/wordcut/carry-checked narrative promos. |
| Tool-agnostic camera vocabulary (22 moves, 9 look-alike pairs), Nolan-style time/space continuity, shot lists & cut critiques | `shot-director` | Pairs upstream with Stage 1 (`story`) to sharpen camera instructions before generating keyframes/clips. |
| Animate still artwork into WebGL2 depth-parallax films (`depthshot.js`) with water/energy masks and Blender CG | `still-to-film` | Depth-displaced still-image cinematography vs `motion-video-production`'s multi-stage gated production. |
| Standalone local FFmpeg editing, lossless cuts, silence/filler cuts, captions/karaoke, HDR-to-SDR, or platform delivery compliance | `ffmpeg-skill` | General local FFmpeg execution ("the hands") for ad-hoc edits or post-render multi-platform packaging. |
| Offline local zero-shot voice cloning TTS (23 langs incl. Indonesian/Malay, Apache-2.0 0.6B) | `audio8-tts` | Great local/offline voiceover option for Stage 5 (`audio`) when ElevenLabs/Fish Audio/composio credits are unavailable. |
| General HTML+GSAP Studio (`npx hyperframes` CLI), palettes, transitions, talking-head beats | `hyperframes` | General HyperFrames toolkit; `motion-video-production` bundles a pinned `engines/hyperframes/` starter wired to `gate.py`. |
| Pure HTML5 `<canvas>` (`renderAt(t)`) videos & code asset kits / talking-head post-production / 2D art cloning / offline studio / SVML UGC | `motlab` / `herk-edit-kit` / `reelmimic` / `showtime` / `hypit` / `openmotion` | Use those specialized engines when their specific format (canvas, talking-head cuts, watercolor/cel 2D, offline PR/Manim studio, SVML) is the primary goal. |

## 3. Critical Operational Quirks & Windows Notes

1. **Preserve Korean Headers in `STORY.md` & Add Hex Colors in `character.txt`**:
   - Upstream `SKILL.md`, `templates/STORY.md`, and `harness/gate.py` use Korean headings and gate messages. Keep the exact Korean field/table headings from `templates/STORY.md` when filling values in Indonesian or English so `gate.py story` parses them cleanly.
   - When writing `character.txt` in Indonesian or English, always include explicit `#RRGGBB` hex color codes alongside color names so `gate.py character` detects them.
2. **Never Install `node_modules` Inside `skills/motion-video-production/`**:
   - Always copy the chosen engine to the target project first (`cp -R "$SKILL_ROOT/engines/remotion/." "$PROJECT_ROOT/engine"` or `engines/hyperframes/.`), then run `npm ci` inside `$PROJECT_ROOT/engine`.
3. **Windows Execution Notes**:
   - Python gates (`harness/gate.py`, `scripts/beat-grid.py`, `scripts/dupcheck.py`) and Node timeline tools (`timeline/serve.mjs`, `apply.mjs`, `build.mjs`) run natively on Windows with `python` and `node` (Node.js 24+).
   - Shell scripts (`scripts/verify.sh`, `scripts/clipsheet.sh`, `scripts/key-plate.sh`, `scripts/mix-mux.sh`, `harness/selftest.sh`) require Bash / WSL (upstream tested on macOS/Linux; prefer WSL on Windows when running `.sh` pipelines).
   - `scripts/ref-analyze.py` requires optional `opencv-python-headless` + `numpy` (`scripts/requirements-ref.txt`) inside a virtualenv.
4. **Verification Honesty Rules**:
   - Never pipe `gate.py` output through `| tail` (it masks the exit code; Gotcha G21).
   - Never fabricate `qa/clips-review.md` or `qa/review.md` `REVIEWED:` entries without actually inspecting frame strips / contact sheets or receiving human confirmation.
   - Always ask before spending paid credits on ElevenLabs, Fish Audio (`vo.mjs` via `composio`), Suno, or external video generators.

## 4. License Separation Guardrail

- **`motion-video-production` skill docs, harness, scripts, timeline & templates**: **MIT License** (`LICENSE` & `NOTICE.md`).
- **Remotion (`engines/remotion/`)**: Separate license - free for individuals and for-profit companies with up to 3 employees; companies with **4 or more employees** need a paid Remotion Company License.
- **HyperFrames (`engines/hyperframes/`)**: **Apache-2.0** (no company-size restriction); verify GSAP's standard license (`https://gsap.com/standard-license`) before commercial release.
- **External AI Services & Voices**: Follow `references/cost-rules.md` and `references/licensing.md` (free tiers of ElevenLabs/Suno/Fish Audio are non-commercial; never clone celebrity, politician, or copyrighted character voices).
