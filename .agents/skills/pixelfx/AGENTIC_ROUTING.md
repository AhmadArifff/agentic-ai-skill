# Agentic AI Hub Routing & Hybrid Library Notes for `pixelfx`

This companion file sits alongside the unmodified upstream [`SKILL.md`](./SKILL.md) from [patch-gg/pixelfx](https://github.com/patch-gg/pixelfx) (`v0.3.1`, **MIT License** in [`LICENSE`](./LICENSE); see [`NOTICE.md`](./NOTICE.md) for Hugo Duprez, Hollow Crown, and Patch Pixel font attributions).

## 1. Hybrid Layout (Zero-Install Standalone Library)

- **Inside `skills/pixelfx/` (Lightweight Skill, 6 files, ~88 KB)**: Holds `SKILL.md`, [`references/AUTHORING.md`](./references/AUTHORING.md) (effect contract, painter API, and quality bar), [`references/CATALOG.md`](./references/CATALOG.md) (244-effect index), `LICENSE`, `NOTICE.md`, and this routing guide.
- **Standalone Library Checkout (`C:\Users\ASUS\pixelfx`)**: Contains all **244 procedural effects + 12 chained moves + core engine (`src/core/`, `src/fx/`)** and all zero-dependency Node CLI tools (`tools/list.mjs`, `tools/render.mjs`, `tools/new.mjs`, `tools/check.mjs`, `tools/act.mjs`, `tools/sheets.mjs`, `tools/serve.mjs`). **No `npm install` step is needed**; tools run directly with Node 18+ (and optional `ffmpeg` on PATH for `--gif` / `--mp4`).

### Quick CLI Commands (Run Inside `C:\Users\ASUS\pixelfx`)
```powershell
cd C:\Users\ASUS\pixelfx
node tools/list.mjs frost                          # Search 244 effects by keyword/tag
node tools/render.mjs ice/frost-nova               # Render contact sheet PNG
node tools/render.mjs ice/frost-nova --sheet       # Export transparent PNG + Aseprite JSON
node tools/act.mjs melee/sword-slash --sheet       # Bake character + hitstop + target act
node tools/check.mjs ice/frost-nova                # Check spills, loop seams, unseeded RNG, speed
node tools/new.mjs arcane/my-spell --loop          # Scaffold a new custom procedural effect
node tools/serve.mjs                               # Launch interactive local gallery
```

## 2. Zero-Overlap Routing (`pixelfx` vs Sibling Game, 3D & Animation Skills)

| Creative Goal | Route / Pair With | Why |
| :--- | :--- | :--- |
| **Procedural pixel-art VFX, game juice, 2D sprite-sheet PNG+JSON (Aseprite format), or 12fps character combat acting (`createAct` with hitstop/shake/push)** for Canvas, Phaser, PixiJS, Three.js, Godot, or Unity | **`pixelfx`** (`skills/pixelfx/SKILL.md` + `C:\Users\ASUS\pixelfx`) | Dedicated zero-dependency 2-buffer (`color` + additive `light`) pixel VFX engine with 244 ready effects and draft-render-look-refine authoring loop. |
| **Build a complete playable 2D/3D web or engine game** (Design & Asset Canvas, multiplayer, automated playtest) | `ohmygame-studio` (pair with `pixelfx` for pixel VFX sprite sheets or live canvas FX) | Full game project orchestration and playtesting (`game_use`). |
| **Build a rotatable Three.js 3D miniature pixel-art diorama on a slab** | `diorama` | Full 3D Three.js slab diorama staging and Playwright QA harness. |
| **Produce a narrated/story 2D pixel-art film (480x270 framebuffer) or clone reference video pacing** | `reelmimic` (`engines/pixel-art/`) | Full linear video storytelling & reference rhythm cloning rather than reusable game VFX sprite sheets. |
| **Build reusable vector/SVG/3D brand video asset kits** (logos, rigged 2D mascots, transitions) | `motlab-assets` / `logo-design` | Brand video asset kits and SVG brand marks rather than pixel-art game VFX. |

## 3. Publishing & Licensing Guardrails
- **Patch Publishing Opt-In**: Never install `@patchgg/cli` (`pch`) or run `pch publish` without explicit user approval (publishing makes the game public).
- **License Separation**: All code and effects are **MIT**; note per [`NOTICE.md`](./NOTICE.md) that the `Patch Pixel` font in `C:\Users\ASUS\pixelfx\gallery\fonts` is Patch's own font and is NOT covered by the MIT license.
