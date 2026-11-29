---
name: instagram-agent
description: >-
  Complete 13-module Instagram content, growth, and engagement operating kit
  (Jakeschincariol/instagram-agent-skill, MIT, zero API keys, write-only).
  Covers Reel scripting with 26 hook formulas and timed beat sheets (ig-reel),
  niche outlier swipe-file ranking (ig-viral), feed-preview caption linting
  with the 125-char "... more" box and 5-hashtag cap (ig-caption), 1080x1350
  carousels (ig-carousel), DM-driving Stories (ig-story), 100-point 12-part
  profile scoring (ig-profile), weekly content planning (ig-plan), AI slop and
  invisible-watermark removal plus 5-check human scoring (ig-human), outbound
  commenting (ig-comment), comment triage and replies (ig-reply), DM outreach
  and follow-ups (ig-dm), long-form repurposing (ig-repurpose), and Instagram
  insights post-mortems (ig-audit). Includes 6 zero-dependency Python stdlib
  tools and 3 JSON datasets. Use whenever the user asks to write Instagram
  Reels, hooks, captions, carousels, Stories, bios, comments, replies, DMs,
  weekly IG calendars, repurpose long content for Instagram, audit IG insights,
  or strip AI slop and em dashes from social copy.
---

# Instagram Agent (`instagram-agent`)

> **Upstream Source**: [`Jakeschincariol/instagram-agent-skill`](https://github.com/Jakeschincariol/instagram-agent-skill) (MIT License, bundled in [`LICENSE`](./LICENSE)).
> **Core Principle**: **Write-only, human-in-the-loop.** Nothing is ever auto-posted, auto-commented, auto-DMed, or scraped. The agent drafts, scores, and lints locally; the human approves and posts.
> **Runtime**: 100% local, zero API keys, zero external Python dependencies (Python 3 stdlib only).

---

## 1. Progressive Disclosure: 13-Module Dispatch Table

Load ONLY the specific module file(s) under `modules/` that match the user's request. Keep all 13 `modules/ig-*` folders as direct siblings so cross-module imports (specifically `modules/ig-viral/swipe.py` importing `../ig-reel/hooks.json` and `../ig-reel/hookscore.py`) always resolve without modification.

| User Intent / Trigger | Module to Read First | Bundled Tools & Datasets |
| :--- | :--- | :--- |
| Write a Reel script, hook options, voiceover, or beat sheet | [`modules/ig-reel/SKILL.md`](./modules/ig-reel/SKILL.md) | `hooks.json` (26 formulas), `hookscore.py`, `beats.py` |
| Research niche viral outliers and build a swipe file | [`modules/ig-viral/SKILL.md`](./modules/ig-viral/SKILL.md) | `swipe.py` (ranks by multiple over account median) |
| Write/lint caption, check 125-char "... more" fold & hashtags | [`modules/ig-caption/SKILL.md`](./modules/ig-caption/SKILL.md) | `caption.py` (feed box preview, 5-hashtag cap, SEO check) |
| Build a swipeable carousel (cover + slide copy + 1080x1350 plan) | [`modules/ig-carousel/SKILL.md`](./modules/ig-carousel/SKILL.md) | Editorial slide structure + safe-zone rules |
| Sequence daily Instagram Stories & sticker-to-DM funnels | [`modules/ig-story/SKILL.md`](./modules/ig-story/SKILL.md) | Frame-by-frame sequence & sticker triggers |
| Score an Instagram profile out of 100 and rewrite weak sections | [`modules/ig-profile/SKILL.md`](./modules/ig-profile/SKILL.md) | `rubric.json` (12-part, 100-point weighted rubric) |
| Build a weekly posting calendar & daily engagement plan | [`modules/ig-plan/SKILL.md`](./modules/ig-plan/SKILL.md) | Weekly cadence & format mix control room |
| Strip em dashes, AI slop, & invisible chars; run 5-check panel | [`modules/ig-human/SKILL.md`](./modules/ig-human/SKILL.md) | `slop.json` (154 terms / 18 invisible classes), `humanize.py`, `detect.py` |
| Write authentic outbound comments on niche posts/reels | [`modules/ig-comment/SKILL.md`](./modules/ig-comment/SKILL.md) | Non-bot comment patterns & batch workflow |
| Triage and reply to comments (leads, questions, critics, haters) | [`modules/ig-reply/SKILL.md`](./modules/ig-reply/SKILL.md) | Priority sorting & thread engagement rules |
| Draft Instagram DMs (keyword delivery, warm outreach, collabs) | [`modules/ig-dm/SKILL.md`](./modules/ig-dm/SKILL.md) | First message + two non-spammy follow-ups |
| Repurpose YouTube, podcast, blog, or call into IG Reels/carousels | [`modules/ig-repurpose/SKILL.md`](./modules/ig-repurpose/SKILL.md) | Angle extraction into multi-format week |
| Post-mortem on past Instagram Insights & retention/reach data | [`modules/ig-audit/SKILL.md`](./modules/ig-audit/SKILL.md) | Winner/loser diagnosis & stop-doing list |

**Mandatory Final Pass**: Run [`modules/ig-human/SKILL.md`](./modules/ig-human/SKILL.md) (`humanize.py` + `detect.py`) on EVERY caption, Reel script, carousel copy, Story text, comment, reply, or DM before presenting it to the user.

---

## 2. Voice Profile & Zero-Fabrication Rules

1. **Voice Profile (`voice.md`)**:
   - Check `~/.claude/instagram/voice.md` (or a project-local `voice.md` if working for a specific client brand).
   - If missing, start from [`templates/voice.md`](./templates/voice.md): ask the user for 3 existing posts/Reels or 4 quick facts (who they talk to, what they sell/do, words they actually use, words they refuse to use) and save the profile.
   - If `~/.claude/instagram/swipe.md` exists (generated by `ig-viral`), read it before drafting Reels so niche-proven hook formulas override generic defaults.
2. **Never Fabricate Proof or Numbers**:
   - Never invent revenue figures, client counts, retention percentages, or anecdotes.
   - When a strong hook or proof slot needs a real fact the user has not supplied, insert a clear placeholder such as `{{your number}}` or `{{your client result}}` and ask the user for the real detail.

---

## 3. Executable Local Python Tools (Zero Dependencies)

Run all 6 scripts from the skill directory (or with full paths) using `python -B` on Windows (`python3 -B` on macOS/Linux) so no `__pycache__/` folders are created inside `skills/`.

### A. Hook Scoring (`modules/ig-reel/hookscore.py`)
Scores a Reel's opening line across 5 local heuristics (under-3s spoken length, concrete markers, stakes, front-loaded payload, viewer targeting).
```powershell
python -B skills/instagram-agent/modules/ig-reel/hookscore.py --hook "I lost $18,000 on one missing contract."
python -B skills/instagram-agent/modules/ig-reel/hookscore.py hooks.txt
python -B skills/instagram-agent/modules/ig-reel/hookscore.py hooks.txt --json
```

### B. Timed Beat Sheet (`modules/ig-reel/beats.py`)
Converts a spoken script into timecodes (default 165 WPM; override via `--wpm`) and flags hooks past 3.0s, beats past 4.0s, runs of 3+ abstract lines, and target-length drift.
```powershell
python -B skills/instagram-agent/modules/ig-reel/beats.py script.txt --target 30
python -B skills/instagram-agent/modules/ig-reel/beats.py script.txt --wpm 180 --target 45 --json
```

### C. Feed Caption Preview & Linter (`modules/ig-caption/caption.py`)
Renders the exact ~125-character visible feed box before `... more` and runs 8 checks including Instagram's 5-hashtag cap (enforced Dec 18, 2025), filler hashtag detection, non-clickable URLs, single CTA check, and SEO keyword coverage.
```powershell
python -B skills/instagram-agent/modules/ig-caption/caption.py caption.txt
python -B skills/instagram-agent/modules/ig-caption/caption.py caption.txt --keywords "client contract,proposal template" --json
```

### D. Slop & Watermark Stripper + 5-Check Detector (`modules/ig-human/humanize.py` & `detect.py`)
Pass 1 strips 18 classes of invisible Unicode characters (`Cf`, ZWJ, soft hyphen, BOM, NBSP). Pass 2 normalizes em dashes (`U+2014` -> `,`), curly quotes, and ellipses. Pass 3 replaces 154 slop words/phrases from `slop.json` while preserving URLs and flagging 16 structural tells for manual rewrite. `detect.py` scores 0-100 across 5 local heuristics (burstiness, specificity, stock vocabulary, typographic fingerprint, voice).
```powershell
python -B skills/instagram-agent/modules/ig-human/humanize.py draft.txt --report
python -B skills/instagram-agent/modules/ig-human/humanize.py draft.txt -o clean.txt
python -B skills/instagram-agent/modules/ig-human/humanize.py draft.txt --json
python -B skills/instagram-agent/modules/ig-human/detect.py draft.txt
python -B skills/instagram-agent/modules/ig-human/detect.py before.txt after.txt --json
```

### E. Viral Outlier Swipe-File Ranker (`modules/ig-viral/swipe.py`)
Ranks collected Reels from a TSV (`account`, `followers`, `median`, `views`, `hook`) by multiple over each account's own median views, matches each hook against `../ig-reel/hooks.json`, scores it with `../ig-reel/hookscore.py`, and writes a Markdown swipe file.
```powershell
python -B skills/instagram-agent/modules/ig-viral/swipe.py captured.tsv
python -B skills/instagram-agent/modules/ig-viral/swipe.py captured.tsv --out "$HOME/.claude/instagram/swipe.md"
python -B skills/instagram-agent/modules/ig-viral/swipe.py captured.tsv --json
```

---

## 4. Zero-Overlap Routing Within the Agentic AI Hub

Use `instagram-agent` specifically for **Instagram text, hook/beat writing, profile/insights audits, engagement copy, and swipe-file ranking**. Hand off actual video rendering, cutting, or web UI copy to the matching specialist skill:

| Need | Use This Skill / Role | Why |
| :--- | :--- | :--- |
| Reel hook, spoken script, beat sheet, caption, carousel copy, Story plan, profile/audit, comments/DMs | **`instagram-agent`** | Purpose-built 13-module IG workflow + 6 deterministic text/scoring scripts |
| Cut silences/retakes or edit real camera talking-head Reels/Shorts (9:16) | [`herk-edit-kit`](../herk-edit-kit/SKILL.md) / [`ffmpeg-skill`](../ffmpeg-skill/SKILL.md) | Local FFmpeg video/audio cutting, reframing, loudness, and caption burn-in |
| Render code-based animated promo/motion video (Remotion / HyperFrames / Canvas) | [`motion-video-production`](../motion-video-production/SKILL.md) / [`video-shotcraft`](../video-shotcraft/SKILL.md) / [`hypit`](../hypit/SKILL.md) | Video rendering engines; pair `instagram-agent` for the Reel script + caption |
| Website/app UI microcopy, SaaS landing headlines, general anti-slop prose check | [`antislop-copywriting`](../antislop-copywriting/SKILL.md) + `copywriter` role | Product/web UX writing and Mandatory Delivery Gate compliance |
| Funnel monetization, pricing tiers, offer positioning review | `business-sales-manager` role | Commercial critique and value-based pricing verification |

---

## 5. Honest Guardrails & Upstream Limitations

1. **No Auto-Posting, Scraping, or Bot Engagement**: Never automate Instagram login, posting, mass commenting, DM blasting, or authenticated scraping (violates Instagram Terms of Service and triggers account bans). For `ig-viral`, let the user browse/export their own TSV rows or review publicly shared links manually.
2. **What `hookscore.py` Can and Cannot Predict**: Tested by upstream on 74 transcribed hooks, `hookscore.py` is strong at **catching bad hooks** (greetings, preambles, vague lines, >3s openers: AUC 0.83) but does **not** predict which of two strong hooks will go viral (AUC 0.56). Always trust actual Instagram retention graphs over heuristic scores.
3. **What `detect.py` / `humanize.py` Are and Are Not**: Both run 100% offline heuristics modeled on common AI-writing tells. They do **not** call GPTZero/Originality/Turnitin APIs, cannot guarantee third-party detector verdicts, and do not remove cryptographic/statistical LLM token watermarks.
4. **Live Platform Limits Change**: Hard-coded numbers inside scripts (such as 2,200-char caption limit, ~125-char feed fold, 5-hashtag cap since Dec 18 2025, 1080x1350 carousel aspect ratio, 30-char profile name, 150-char bio) reflect Instagram's state at authoring time. If Instagram's live UI rejects or changes a limit, follow the live platform UI.
5. **Attribution**: Upstream code and prompts are licensed under MIT (`Copyright (c) 2026 Jake Schincariol`, `opusjake.ai`); keep [`LICENSE`](./LICENSE) intact.
