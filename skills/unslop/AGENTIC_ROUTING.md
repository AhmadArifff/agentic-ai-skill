# Agentic AI Hub Routing & Windows Notes for `unslop`

This companion file sits beside the unmodified upstream [`SKILL.md`](./SKILL.md) by **Damir Sokolovsky** ([@heydamir](https://x.com/heydamir), [heydamir/unslop](https://github.com/heydamir/unslop), licensed under **CC BY 4.0** in [`LICENSE`](./LICENSE)). Always retain creator credit in copies, adaptations, and rendered story videos (`unslop by @heydamir`).

## 1. Zero-Overlap Routing (`unslop` vs `antislop*` vs `paint` vs `design-dna`)

| User Need / Workflow Stage | Route / Pair With | Why |
| :--- | :--- | :--- |
| **Rescue, polish, or redline-makeover an existing or vibecoded screen** (dashboard, app, landing page, or live website URL without source code) in 9 ordered designer passes, apply **RTL Arabic/Persian/Urdu/Hebrew rules** (`references/rtl.md`), or render a **<10s redline before/after story video** (`scripts/story.mjs`) | **`unslop`** (`skills/unslop/SKILL.md`) | Dedicated 5-line Product Direction + 9-pass redline workflow (`Spacing -> Color -> Icons -> Copy -> Type -> Layout -> Details -> Visuals -> Motion`), live-URL `snapshot.mjs`, and CSS-morphing `story.mjs`. Respects *Heavy Slop / Light Slop Polish Mode / No Slop* so good screens are never over-redesigned. |
| **Mandatory 4-Block Delivery Gate & 38-rule filter** (R-01..R-38, WCAG AA `contrast-check.py`, zero em dash R-02, zero mobile overflow R-03, code comment hygiene `antislop-code`) | `antislop` + `antislop-*` (complementary final gate) | `antislop` is a governance filter (not a beautifier). Pair cleanly: redesign/polish with `unslop`, then verify the delivered artifact passes the `antislop` Mandatory Delivery Gate. |
| **Greenfield art direction & complete visual universe from scratch** | `paint` / `design-dna` | Builds a brand-new visual universe or extracts 3-dimension Design DNA JSON from reference images rather than redlining an existing vibecoded screen. |
| **Accessible component primitives during `unslop` passes** | `untitled-ui` / `shadcn-ui` / `21st-dev` | Drop-in accessible primitives when replacing raw vibecoded markup. |
| **Standalone multi-scene code animations or talking-head video production** | `motlab` / `code-animation-prompts` / `herk-edit-kit` / `showtime` | Full video production pipelines (`unslop`'s `story.mjs` is strictly for UI unslopping redline morph videos). |

## 2. Windows Notes for `snapshot.mjs` & `story.mjs`

- **Reuse System Chrome on Windows**: Both `scripts/snapshot.mjs` and `scripts/story.mjs` check `process.env.CHROME_PATH` before falling back to macOS/Linux paths. On Windows PowerShell, set:
  ```powershell
  $env:CHROME_PATH="C:\Program Files\Google\Chrome\Application\chrome.exe"
  ```
- **Snapshot a Live Site (No Source Needed)**:
  ```powershell
  node skills/unslop/scripts/snapshot.mjs https://example.com unslop/original.html --dark
  ```
- **Render a Redline Story Video (<10s Square or `--wide` 16:9)**:
  ```powershell
  node skills/unslop/scripts/story.mjs unslop-story/story.html unslop-story.mp4
  # Preview live in browser first:
  node skills/unslop/scripts/story.mjs unslop-story/story.html --play
  ```
- **Dependencies**: Requires `playwright` (or `playwright-core`) resolvable from the target project directory, plus `ffmpeg` on `PATH` for MP4 export.
