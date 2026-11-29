---
name: remocn
description: >-
  Pick, install, and compose Remocn components for Remotion videos: 900+
  MIT-licensed Remotion animations, transitions, shader backgrounds, captions,
  app-screen simulations (AI chat, Claude Code, v0, terminals), UI primitives,
  and full video templates installed as owned source code via the shadcn CLI
  (`npx shadcn@latest add @remocn/<name>`). Includes 4 structured workflows
  (full video storyboard-to-render, git changelog video, single component add,
  project alias setup), 10 video archetypes, independent scene-reviewer visual
  QA, hosted read-only MCP (`https://remocn.dev/mcp`), and a zero-dependency
  Python catalog & frame-budget CLI (`scripts/remocn_catalog.py`). Use whenever
  building a Remotion video or scene from modular prebuilt components (product
  demo, launch, changelog, feature announcement, CLI demo, pricing reveal,
  testimonial reel, logo bumper, social clip) or configuring `@remocn` in a
  Remotion repository.
---

# Remocn (`remocn`)

> **Upstream Source**: [`Remocn/remocn`](https://github.com/Remocn/remocn) (MIT License, bundled in [`LICENSE`](./LICENSE)).
> **Core Principle**: Copy-paste Remotion components installed into your own repository (`components/remocn/`) via `npx shadcn@latest add @remocn/<name>`. Always read the live component catalog and component `.md` page before writing code; never invent props, defaults, or durations from memory.

---

## 1. Progressive Disclosure: Bundled Workflows, Agents & References

Load only the specific workflow, archetype, or agent file needed for the user's request:

| Need / Trigger | Bundled File to Read | Purpose |
| :--- | :--- | :--- |
| Make a full Remotion video from a brief (storyboard -> setup -> install -> compose -> review) | [`workflows/video/SKILL.md`](./workflows/video/SKILL.md) + [`workflows/video/references/storyboard.md`](./workflows/video/references/storyboard.md) | End-to-end 6-step video production with mandatory storyboard sign-off before coding |
| Turn git tags, commits, merged PRs, or `CHANGELOG.md` into a release video | [`workflows/changelog/SKILL.md`](./workflows/changelog/SKILL.md) | Extracts 3-5 user-facing changes (<40 chars each) and builds with the `changelog` archetype |
| Add a single animation, transition, background, or UI primitive to a Remotion project | [`workflows/add/SKILL.md`](./workflows/add/SKILL.md) | Search, read `.md` docs, run `shadcn add`, wire into `<Sequence>` / `TransitionSeries`, verify with still |
| Configure a Remotion project so `shadcn add @remocn/...` and `@/*` imports work | [`workflows/setup/SKILL.md`](./workflows/setup/SKILL.md) | Configures `components.json`, `tsconfig.json` (`@/*`), and `remotion.config.ts` (`withRemocnAlias`) |
| Plan a beat-by-beat storyboard with exact 30fps frame budgets | [`agents/video-director.md`](./agents/video-director.md) | Planning-only role spec (reads live index & `.md` docs, never guesses props) |
| Run independent visual QA on rendered stills (No Self-Review) | [`agents/scene-reviewer.md`](./agents/scene-reviewer.md) | Renders 3 stills per beat (`entry`, `settled`, `end of hold`) via `npx remotion still` and audits clipping/contrast/slop |
| Video composition strategy, beat structure, and anti-slop quality bar | [`references/anatomy.md`](./references/anatomy.md) | Template vs compose vs build-new judgment and quality rubric |
| Pick one of 10 ready-made video build recipes | [`references/archetypes/index.md`](./references/archetypes/index.md) | Routes to `product-demo`, `changelog`, `feature-announcement`, `oss-showcase`, `cli-tool-demo`, `testimonial-reel`, `year-in-review`, `pricing-reveal`, `logo-bumper` |

---

## 2. Live Catalog Lookup & Zero-Dependency Local CLI (`scripts/remocn_catalog.py`)

Remocn does not bundle a static copy of its 900+ components because they evolve continuously. Use either the **hosted read-only MCP server** (`https://remocn.dev/mcp`, config in [`mcp.json`](./mcp.json): `search_components`, `get_component`, `plan_video`, `preview_component`, zero auth) OR the bundled **zero-dependency Python CLI** (avoids loading the 380 KB index raw into context):

```powershell
# 1. Verify live catalog + MCP reachability and live component count
python -B skills/remocn/scripts/remocn_catalog.py probe

# 2. Search components by keyword, section, vibe, or tier (cached 24h in OS temp dir)
python -B skills/remocn/scripts/remocn_catalog.py search "terminal cli" --vibe tech --limit 8
python -B skills/remocn/scripts/remocn_catalog.py search "wipe" --section Transitions --limit 8

# 3. Fetch exact Markdown reference (props, defaults, usage, avoid-for) for shortlisted components
python -B skills/remocn/scripts/remocn_catalog.py info blur-out-up
python -B skills/remocn/scripts/remocn_catalog.py info whip-pan

# 4. Check if a local Remotion repo is ready for `npx shadcn@latest add @remocn/<name>`
python -B skills/remocn/scripts/remocn_catalog.py check-project ./my-video

# 5. Calculate exact 30fps-storyboard -> 60fps-composition durations & scene-reviewer still frames
python -B skills/remocn/scripts/remocn_catalog.py budget --beats "45+120,150+60,60+60" --transitions "18,15" --fps 60 --target-sec 15
```

If `remocn.dev` is unreachable offline, stop and inform the user. Never invent component names, props, defaults, or frame lengths from memory.

Direct live URLs when using web-fetch tools:
- Index: `https://remocn.dev/llms-components.txt` (full docs index: `https://remocn.dev/llms.txt`)
- Component reference: `<Docs link from index>` (always ends in `.md`, e.g., `https://remocn.dev/docs/typography/blur-out-up.md`)
- Craft standards: `https://remocn.dev/docs/craft/design-defaults.md`, `motion-principles.md`, `anti-patterns.md`

---

## 3. Core Conventions: Two Tiers, Frame Math & Brand Consistency

### A. Two Component Tiers (Different APIs)
1. **Animation Tier (`remocn`)**: Frame-driven animations, transitions, backgrounds, product scenes, UI blocks, and templates.
   - Common props: `speed?: number` (default `1`), `delay?: number` (30fps frames to hold before motion), `scale?: number`, `theme?: "dark" | "light"`, `grain?: boolean`.
   - Shared brand props across scenes: `fontFamily` (preload via `@remotion/google-fonts`), `ink`, `background` (solid or `"transparent"`), `accent`, and `logo` (`ReactNode`). Apply consistent brand props to every scene.
   - Transitions come in two shapes: lowercase factories returning `TransitionPresentation` (e.g., `whipPan(props)` for `TransitionSeries.Transition`) OR self-contained cut components mounted as scenes. Always verify on the `.md` page.
2. **UI Primitives Tier (`remocn-ui`)**: Timeline-driven shadcn-style UI primitives (`button`, `dialog`, `select`, `command-menu`, `tooltip`).
   - State-based props (`state`, `style`, `variant`, `size`, `theme?: Partial<RemocnTheme>`). **No `speed` prop.** Built on `@remocn/remocn-ui` (installed transitively).

### B. Canvas & 30fps-to-60fps Frame Math (Critical!)
- **Canvas Standard**: `1280x720 @ 60fps` (or `1080x1920` vertical / `1080x1080` square when requested).
- **Storyboard Unit vs Composition Unit**:
  - Every `Length` in `llms-components.txt`, every storyboard column (`Own length`, `Hold`, `Sequence`, `Transition out`), and frame props passed to a component (`delay`, staggers) are counted at **30 fps**.
  - When writing a **60 fps** Remotion composition, **double every Remotion-facing frame count**: `<Sequence durationInFrames>`, `from`, `linearTiming({ durationInFrames })`, `springTiming()`, and `meta.durationInFrames` (at other frame rates, scale by `fps / 30`).
  - `Sequence` must NEVER be shorter than the component's `Length` (add hold time >= 30f @30fps after motion settles).
  - In a `TransitionSeries`, adjacent sequences overlap by the transition length: `Planned = sum(Sequence) - sum(Transition)`.
  - `state-driven`, `sustained`, and `transcript-driven` components have no fixed own length; budget them to match the scene or transcript `endMs`.

### C. Craft Rules (Anti-Slop) & Remocn Gotchas
- **Banned in agent-authored additions** (exempt when the component itself IS that effect):
  - No glow halos or blurred color blobs behind headings.
  - No gradient-filled text (emphasize one key word with weight, accent, or highlight).
  - No decorative ALL-CAPS or wide letter-spacing (use sentence case and default tracking).
  - Strictly **one accent color**; neutral everything else; one vibe across the whole video (`paper` stop-motion components only mix with other `paper` components).
  - No simultaneous panel pop-ins; stagger entrances with one focal action per beat.
  - No lorem ipsum, no `"Scene A"` placeholders, no invented generic dashboards, and **NEVER `Math.random()`** (use `random("seed-" + frame)` from `@remotion/random`).
- **Remocn-Specific Gotchas**:
  - Any component with a `ground` prop (`@remocn/gsh`) uses WebGL2: render with `--gl=angle` (CLI) or `chromiumOptions: { gl: "angle" }` or the background renders black.
  - Default image props (`images`, `src`, `covers`) reference demo files in `staticFile(...)` that only exist in the upstream repo; always pass the user's real assets in `public/`.
  - Terminal scroll must be instant step-function `translateY` (never spring/ease); split layouts need `overflow: hidden`; cursor blink must be frame-deterministic (`Math.floor(frame / 30) % 2 === 0`).
  - Install options: `npx shadcn@latest add @remocn/<name>` (canonical) or `npx remotion elements use <Docs URL> --composition <id>` (Remotion 4.0.542+).

---

## 4. Zero-Overlap Routing Within the Agentic AI Hub

| User Need | Primary Hub Skill | Pair / Boundary Notes |
| :--- | :--- | :--- |
| Build a Remotion video from modular shadcn-installed components (900+ animations, AI/terminal/app screens, shaders, changelogs, product demos) | **`remocn`** | Pairs with official Remotion API rules (`remotion.dev`); uses `agents/scene-reviewer.md` for No Self-Review still QA |
| Product promo driven from captured real webpage screenshots with 124 tuned shot cards & Ink Press template | [`video-shotcraft`](../video-shotcraft/SKILL.md) | Use when the video is centered on real page captures & Motion Workbench (`:5198`) |
| 7-stage reference-matched video cloning (OpenCV `ref-analyze.py`, Remotion `carry` probe, `wordcut`, browser timeline `edit.json`) | [`motion-video-production`](../motion-video-production/SKILL.md) | Use when matching a supplied reference video through strict exit-code gates |
| Brief-to-MP4 contract (`BRIEF.md` -> `SPEC.md` -> `REPORT.md`), Film Mode documentaries, 82 art forms, or talking 6-skin characters (HyperFrames/Blender) | [`brief2mp4`](../brief2mp4/SKILL.md) / [`hyperframes`](../hyperframes/SKILL.md) | Non-Remotion HTML+GSAP/Three.js/Blender pipeline |
| Edit existing camera footage, talking-head cuts, loudness, multicam, or karaoke subtitles | [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) / [`herk-edit-kit`](../herk-edit-kit/SKILL.md) | Remocn does not edit raw footage |
| Write Instagram Reel hooks/scripts/captions before rendering a 1080x1920 Remotion clip | [`instagram-agent`](../instagram-agent/SKILL.md) | Hand off approved hook & copy into `remocn` `Social` / vertical canvas |
| Interactive web/app UI components (NOT video) | [`shadcn-ui`](../shadcn-ui/SKILL.md) / [`21st-dev`](../21st-dev/SKILL.md) / [`magic-ui`](../magic-ui/SKILL.md) | `remocn` components are frame-driven for Remotion video only |

---

## 5. Platform & Licensing Guardrails

1. **Windows Compatibility**: **Remocn Studio** (`remocn.studio`) is a macOS and Linux desktop app and is **not available on Windows**. On Windows, always hand off with `npx remotion studio` (browser preview) and `npx remotion render <slug> out/<slug>.mp4 --gl=angle` (add `--gl=angle` whenever `ground` / WebGL2 shaders are used).
2. **Licensing**: Remocn components, plugin, and MCP are **MIT-licensed** (free, no account, owned source code). **Remotion itself** keeps its own license (free for individuals and companies with <= 3 employees; companies with 4+ employees require a Remotion Company License).
3. **MCP Connection (Optional)**: To connect the hosted read-only Streamable HTTP MCP server (`https://remocn.dev/mcp`, zero auth), copy the entry from [`mcp.json`](./mcp.json) into your MCP client config. Never treat the MCP server as a video renderer; rendering always runs locally via Remotion CLI.
