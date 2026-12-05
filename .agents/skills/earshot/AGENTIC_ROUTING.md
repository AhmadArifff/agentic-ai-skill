# Earshot: Agentic AI Hub Routing, Sub-Modules & Audio Licensing Guide

> **Upstream**: [`Leonxlnx/earshot`](https://github.com/Leonxlnx/earshot) (v1.0) | **License**: **MIT** (code) + **CC0 Public Domain** (692 learned source recordings). Every sound rendered by `earshot` (`make`, `make --set`, `sfx`, `kit`, `forge`) is 100% yours for personal, client, game, and **commercial SaaS** use with zero credit required.
> **Critical Install Rule**: Always install from GitHub (`git+https://github.com/Leonxlnx/earshot`), **NEVER** bare `pip install earshot` (the PyPI `earshot` package belongs to an unrelated project!).

---

## 1. Progressive Disclosure Inside `skills/earshot/`

| Component | Local Path | Use When |
| :--- | :--- | :--- |
| **Core Sound Making & Listening** | [`SKILL.md`](./SKILL.md) | Creating UI/game/3D/film SFX from 922 designs (`earshot make`, `make --set ui\|game\|arcade\|film`, howler.js sprites), building missing sounds from recorded parts (`earshot build`, 99 cookbook recipes), film SFX bank & kits (`earshot sfx`, `kit`), audio-to-code (`fit`, `forge`), & CPU listening/critique (`describe`, `match`, `rank`, `find`, `timeline`, `sheet`, `critique`, 20 MCP tools) |
| **Real-Sound Film Soundtrack Pipeline** | [`modules/real-sound/SKILL.md`](./modules/real-sound/SKILL.md) | Building realistic film soundtracks from licensed real recordings: sourcing + license audit (`licences.py`), music editing (`arrange.py`), JSON sound design (`design-format.md`), mixing/mastering (`mix.py`, `master.py`, `mux.mjs`), automated QA (`qa.py`, `audit.py`), and credits (`credits.py`) |
| **Slash Command Prompts** | [`commands/make.md`](./commands/make.md) & [`commands/make-set.md`](./commands/make-set.md) | Structured workflows for one-shot SFX (`/earshot:make`) and cohesive full sets (`/earshot:make-set ui\|game\|arcade\|film [theme]`) |
| **Zero-Dependency Hub Helper** | [`scripts/earshot_helper.py`](./scripts/earshot_helper.py) | Preflight tool check, ready-made set cheat sheet, and `.mcp.json` generator (`EARSHOT_THREADS=3`) |

---

## 2. Zero-Overlap Routing Across Hub Audio, Video & Game Skills

| Need | Primary Hub Skill | Boundary |
| :--- | :--- | :--- |
| **Sound effects (SFX), UI tactile clicks/toggles/notifications, foley, ambience loops, game SFX/sprites, film whooshes/risers, audio QA & soundtrack verification** (CPU-only, MIT + CC0) | **`earshot`** | Dedicated SFX synthesis, foley, recipe builder, and agent audio-listening specialist |
| **Human speech / voiceover / voice cloning / narration** (multilingual Indonesian/English/Chinese) | [`voxcpm`](../voxcpm/SKILL.md) / [`audio8-tts`](../audio8-tts/SKILL.md) | `earshot` does NOT generate speech, singing, or full songs; pair `voxcpm`/`audio8-tts` for voice + `earshot` for SFX/foley/mix verification |
| **HTML-native video & motion graphics** | [`hyperframes`](../hyperframes/SKILL.md) / [`lemo-opuscar`](../lemo-opuscar/SKILL.md) / [`motlab`](../motlab/SKILL.md) / [`brief2mp4`](../brief2mp4/SKILL.md) | Video rendering engines; use `earshot make --set film`, `earshot kit init --preset launch`, or `modules/real-sound/` to score & verify their audio tracks |
| **Pixel-art VFX sprites, 3D dioramas, interactive 3D simulators & games** (including `agentic-office-os` SaaS!) | [`pixelfx`](../pixelfx/SKILL.md) / [`diorama`](../diorama/SKILL.md) / [`ohmygame-studio`](../ohmygame-studio/SKILL.md) / [`teardown`](../teardown/SKILL.md) | Visual/3D game & app engines; pair with `earshot make --set ui --format webm,mp3 --sprite sprite` or `--set game` for Safari-compatible web audio sprites |
| **Video/audio cutting, loudness mastering, silence removal, format conversion** | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Deterministic FFmpeg post-production (FFmpeg on PATH also enables `.ogg`/`.webm`/`.mp3`/`.m4a` output in `earshot`) |

---

## 3. Windows & MCP Quick Commands

```powershell
# 1. Preflight check (earshot CLI, ffmpeg, uv, modules/real-sound, doctor status)
python -B skills/earshot/scripts/earshot_helper.py preflight

# 2. Generate a single SFX (zero model download, CPU only, WAV needs no ffmpeg)
earshot make "a soft tactile button click" -o click.wav

# 3. Generate a complete web-ready UI or Game audio sprite set (Safari + Chrome safe: webm,mp3)
earshot make --set ui -o public/sounds --format webm,mp3 --sprite sprite
earshot make --set game -o public/sounds --format webm,mp3 --sprite sprite
earshot make --set film -o audio/film --format wav

# 4. Print ready-to-paste .mcp.json entry (20 MCP tools, EARSHOT_THREADS=3)
python -B skills/earshot/scripts/earshot_helper.py mcp-config

# 5. Optional: Upgrade later to include CPU listening/critique models (~1.1 GB download / 2.2 GB disk)
# uv tool install --python 3.12 --force "earshot[listen,mcp] @ git+https://github.com/Leonxlnx/earshot"
# earshot doctor --fetch
```

### Important Operational Notes
- **First-run Numba JIT warm-up**: The very first `earshot make` call compiles Numba synthesis loops once and caches them on disk; all subsequent calls start quickly.
- **Web Audio Formats**: Use `--format webm,mp3` for web apps/games (Ogg Vorbis lacks support in Safari < 18.4); use `.ogg`, `.webm`, `.wav`, or `.flac` for seamless ambience loops (`.mp3`/`.m4a` introduce encoder padding gaps at loop seams).
- **Offline Listening**: Set `EARSHOT_OFFLINE=1` after `earshot doctor --fetch` to guarantee zero Hugging Face Hub network contact.
- **Optional Gemini Critique (`earshot llm`)**: Requires the `llm` extra, your own `GEMINI_API_KEY` env var (never write keys into files), and explicit `--yes-upload` consent.
