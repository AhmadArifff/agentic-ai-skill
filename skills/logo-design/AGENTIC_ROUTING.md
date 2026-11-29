# Agentic AI Hub Routing, Hybrid Library & Windows Notes for `logo-design`

This companion file sits alongside the unmodified upstream [`SKILL.md`](./SKILL.md) from [kaankiziltug/logo-design-skill](https://github.com/kaankiziltug/logo-design-skill) (**MIT License** in [`LICENSE`](./LICENSE) for skill text, scripts, templates, and catalog metadata).

## 1. Hybrid Layout & Trademark Compliance

- **Inside `skills/logo-design/` (Lite MIT Edition, 33 files, ~2.2 MB)**: Contains the full `SKILL.md`, all 14 `references/*.md`, all 9 dependency-free Python `scripts/*.py`, both `templates/`, `catalog.json`, `classifications.json`, `stats.json`, `LICENSE`, and `TRADEMARKS.md`. All metadata searches (`search_library.py`) and SVG auditing/rendering/export scripts work directly from this folder.
- **Standalone Full SVG Visual Library (`C:\Users\ASUS\logo-design-skill`)**: Keeps the **1,432 third-party trademarked `.svg` reference files** (`8.08 MB`, excluded from Git to avoid 2,864 tracked files and non-MIT trademarked assets) plus the interactive local browser gallery:
  - Visual gallery: `C:\Users\ASUS\logo-design-skill\skills\logo-design\assets\library\gallery.html`
  - Reference SVGs (for visual peer test & competitor shelf test in `preview_sheet.py`): `C:\Users\ASUS\logo-design-skill\skills\logo-design\assets\library\svg\`
- **Trademark Rule ([`TRADEMARKS.md`](./TRADEMARKS.md))**: The 1,432 reference SVGs are trademarks of their respective owners, included strictly for studying geometry, typology, and avoiding look-alikes. **Never copy, trace, or redistribute them as new logos.**

## 2. Zero-Overlap Routing (`logo-design` vs Sibling Design & Asset Skills)

| Creative Goal | Route / Pair With | Why |
| :--- | :--- | :--- |
| **Design, redesign, critique, audit, or export a logo, wordmark, monogram, app icon, favicon set, or brand guidelines** | **`logo-design`** (`skills/logo-design/SKILL.md` + `scripts/*.py`) | Dedicated 7-phase identity workflow with mandatory greyscale concept checkpoint, optical corrections, `svg_audit.py`, `preview_sheet.py`, `presentation_board.py`, and `export_variants.py`. |
| **Redline-polish or rescue an existing vibecoded UI screen** (dashboard, app, landing page, RTL, redline story video) | `unslop` | UI screen redline makeover rather than geometric brand-mark construction. |
| **Enforce 38-rule Mandatory Delivery Gate & WCAG AA filter** across web UI/copy/code | `antislop` + `antislop-*` | Governance quality gate across all deliverables. |
| **Create full web/app visual universe & design tokens or extract Design DNA JSON** | `paint` / `design-dna` | Full UI design systems that adopt the brand mark produced by `logo-design`. |
| **Animate a finished brand logo into a code-as-video intro or reusable brand video asset kit** | `motlab` + `motlab-assets` / `code-animation-prompts` | Motion and video production consuming the production SVG delivered by `logo-design`. |
| **Find character pose, depth-map, outfit, or portrait photo references for AI image generation** | `posewear` | Character/costume visual reference catalog rather than SVG logo identity design. |

## 3. Windows Execution Notes

- **Use `python` (not `python3`) on Windows**: As noted in `SKILL.md`, run all scripts with `python`:
  ```powershell
  python skills/logo-design/scripts/search_library.py --industry payments-fintech --summary
  python skills/logo-design/scripts/svg_audit.py my-logo.svg
  python skills/logo-design/scripts/render_png.py --which
  ```
- **When running competitor shelf tests (`preview_sheet.py --refs-industry ...`)**: Execute `preview_sheet.py` from `C:\Users\ASUS\logo-design-skill\skills\logo-design\` (where all 1,432 reference SVGs reside) so competitor SVGs embed cleanly into the HTML test sheet.
