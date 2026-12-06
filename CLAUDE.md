# CLAUDE.md - Universal Claude Code Bridge for Agentic AI

This repository uses [`AGENTS.md`](./AGENTS.md) as the single source of truth (< 24 KB Zero-Truncation Core Router) across Antigravity, Claude Code, Codex CLI, Cursor, Windsurf, and Gemini CLI.

## Required Startup Reading Order
1. Read [`AGENTS.md`](./AGENTS.md) in full (4-Tier Roles, 9 Always-On Rules, Mandatory Delivery Gate 4-Blok, and 7-Cluster Skill Map).
2. Respect **Local Rules Precedence**: if working inside a child project with local rules, local technical rules remain sovereign while global pillars (`00` Guardrails, `01` Core Flow/Edge-Case, `02` Cognitive Mentor, `03` Commercial Core-Value) apply additively.
3. Load skills progressively from [`knowledge/catalog/`](./knowledge/catalog/) and read the specific `skills/<name>/SKILL.md` only when relevant to the active task.
4. Before any non-trivial code edit, follow the Review Gate in [`workflows/task-review-protocol.md`](./workflows/task-review-protocol.md) (`[CORE FLOW]` vs `[DI LUAR CORE FLOW]`, Data Impact Simulation, Target Matrix, and Commercial Core-Value Check).

## Optional Global Sync for Claude Code
```bash
node scripts/sync-global-and-spoke.js --target claude
```
