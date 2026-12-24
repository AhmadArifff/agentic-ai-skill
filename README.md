# Agentic AI: Universal Multi-Agent Orchestration & Governance Hub

![Skills](https://img.shields.io/badge/Skills-87_Modular-2563EB?style=flat-square)
![Roles](https://img.shields.io/badge/Roles-24_Across_4_Tiers-0F766E?style=flat-square)
![Personas](https://img.shields.io/badge/Expert_Personas-16_Mental_Models-7C3AED?style=flat-square)
![Case-Bank](https://img.shields.io/badge/Verified_Cases-35_Dual_Approved-059669?style=flat-square)
![Compatibility](https://img.shields.io/badge/Agents-Antigravity_%7C_Claude_Code_%7C_Codex_%7C_Cursor_%7C_Windsurf_%7C_Copilot_%7C_Gemini_CLI-111827?style=flat-square)
![License](https://img.shields.io/badge/License-MIT-D97706?style=flat-square)

**Universal Master Hub** untuk mengubah AI coding agent Anda menjadi tim engineering, desain, QA, video/3D studio, sekaligus mentor dan strategis komersial yang disiplin. Dibangun di atas siklus **OODA (Observe -> Orient -> Decide -> Act)**, pemisahan tegas **Builder vs. Reviewer (*No Self-Review*)**, **4 Pilar Always-On (`00`-`03`)**, **16 Expert Personas DNA**, **24 Peran Spesialis**, dan **87 Skill Modular** yang siap dipasang di **semua platform AI coding modern**.

---

## Ringkasan Ekosistem (Live Verified)

| Komponen | Kapasitas Saat Ini | Single Source of Truth |
| :--- | :---: | :--- |
| **Skill Modular** | **87 Skills** | 43 repo GitHub/open-source ([upstream-repos-registry.md](./knowledge/upstream-repos-registry.md)) + 44 bawaan hub; terbagi rapi ke **7 klaster modular** ([knowledge/catalog/](./knowledge/catalog/)) |
| **Hirarki Peran** | **24 Roles** | 4 tier (`5 Orchestration`, `9 Builders`, `7 Reviewers`, `3 Governance`) di [`01-roles/`](./01-roles/) |
| **Expert Personas DNA** | **16 Personas** | Model mental kelas dunia untuk mengeliminasi AI slop di [`01-roles/EXPERT_PERSONAS_DNA.md`](./01-roles/EXPERT_PERSONAS_DNA.md) |
| **Aturan Always-On & Domain** | **14 Rules** | 4 pilar inti always-on (`00` Guardrails, `01` Core Flow/Edge-Case, `02` Cognitive Mentor, `03` Commercial Core-Value) + 10 aturan domain (`10`..`50`) |
| **SOP & Blueprint** | **10 Workflows + 16 Knowledge** | Review Gate, Post-Dev QA, Add-New-Skill + Auto-Threshold Scaling Alarm, & playbook enterprise |
| **Memori Organisasi** | **35 Verified Cases** | Pola produksi dual-approval (`qa-engineer` + `tech-critic`) di [`04-case-bank/`](./04-case-bank/) + 46 studi kasus bug di [`knowledge/bug-cases.md`](./knowledge/bug-cases.md) |
| **Child Spoke Scaffolder** | **10 Presets** | Generator `.agents/` untuk proyek baru (`npm run spoke:scaffold`, 180 referensi skill tervalidasi) |
| **Konteks & Kesehatan** | **0 Byte Terpotong** | `AGENTS.md` Core Router (< 24 KB cap) + frontmatter `SKILL.md <= 320 char` + `npm run test:system` **8/8 PASS** |

### Cocok Untuk Siapa?

| Kalangan / Pengguna | Manfaat Langsung Setelah Clone |
| :--- | :--- |
| **Solo Developer & Indie Hacker** | Punya 24 peran otomatis (PM, Backend, Frontend, QA, Security, Tech Critic, Sales) tanpa harus menulis prompt panjang berulang kali. |
| **Tim Engineering Fullstack & B2B/ERP** | Disiplin Review Gate sebelum koding, pemisahan `[CORE FLOW]` vs Edge-Case + simulasi data, Zero-Direct-CRUD, dan perlindungan commit rekan tim. |
| **Kreator Video & Clip Content Reward Studio** | 26 skill video/audio/TTS/SFX (`hyperframes`, `herk-edit-kit`, `ffmpeg-skill`, `earshot`, `voxcpm`, `instagram-agent`) + kalkulator payout CPM `value_calc.py`. |
| **3D WebGL, Diorama & Game Builder** | 15 skill 3D/game (`Three.js` 10 modul, `diorama`, `teardown`, `3d-configurator-simulator`, `pixelfx`, `ohmygame-studio`) lengkap dengan QA visual Playwright. |
| **Developer & Pelajar yang Ingin Naik Level** | Setiap solusi dijelaskan dengan **4-Pilar Reasoning** (Apa Masalah, Kenapa, Bagaimana + Analogi, Solusi) + **Global Learning Vault** anti-lupa lintas proyek. |

---

## Instalasi Universal Lintas Semua Platform AI Agent

Repositori ini dirancang **tool-agnostic** dan membawa entry bridge standar ([`AGENTS.md`](./AGENTS.md), [`CLAUDE.md`](./CLAUDE.md), [`GEMINI.md`](./GEMINI.md)) sehingga bisa langsung dipakai di platform AI coding apa pun (Windows, macOS, maupun Linux).

### Langkah Awal Wajib (Semua Platform)
```bash
# 1. Clone repositori
git clone https://github.com/AhmadArifff/agentic-ai-skill.git
cd agentic-ai-skill

# 2. Instal dependensi inti & validasi kesehatan sistem (8/8 PASS)
npm run setup
npm run test:system
npm run case:validate
```

### Panduan Aktivasi Per Platform AI Agent

| Platform AI Agent | File Entry Auto-Load | Cara Install Global / Per Proyek |
| :--- | :--- | :--- |
| **Google Antigravity** | `AGENTS.md` + `~/.gemini/config/` | Jalankan `node scripts/sync-global-and-spoke.js` (otomatis sync `AGENTS.md`, rules `00`-`03`, 7 katalog, & 87 skill ke `~/.gemini/config/`). |
| **Claude Code** | `CLAUDE.md` + `~/.claude/skills/` | Jalankan `node scripts/sync-global-and-spoke.js --target claude` (otomatis sync rules, katalog, & 87 skill ke `~/.claude/` tanpa menimpa `CLAUDE.md` lama Anda). |
| **OpenAI Codex CLI** | `AGENTS.md` + `~/.codex/skills/` | Jalankan `node scripts/sync-global-and-spoke.js --target codex` (otomatis sync rules, katalog, & 87 skill ke `~/.codex/`). |
| **Sync Semua Sekaligus** | Antigravity + Claude + Codex | Jalankan `node scripts/sync-global-and-spoke.js --target all`. |
| **Cursor IDE** | `AGENTS.md` / `.cursor/rules/` | Buka folder repo langsung (Cursor otomatis membaca `AGENTS.md`), atau salin `AGENTS.md` & `rules/00..03-*.md` ke `.cursor/rules/` proyek Anda. |
| **Windsurf / Cascade** | `AGENTS.md` / `.windsurfrules` | Arahkan `.windsurfrules` ke `AGENTS.md` atau jalankan `npm run spoke:scaffold -- --target /path/proyek` untuk memasang `.agents/` di proyek target. |
| **Gemini CLI** | `GEMINI.md` / `AGENTS.md` | Sudah tersedia bridge [`GEMINI.md`](./GEMINI.md) di root repo yang langsung merujuk ke `AGENTS.md` dan katalog skill. |
| **GitHub Copilot (VS Code)** | `.github/copilot-instructions.md` | Buat `.github/copilot-instructions.md` di proyek Anda dengan 1 baris pointer: *"Follow all governance rules, 4-Pillar reasoning, Core Flow audit, and skill routing in `AGENTS.md` and `.agents/`."* |

### Perintah Harian & Utility CLI (Zero-Dependency)
```bash
# Buat starter pack .agents/ untuk proyek baru (10 preset domain)
npm run spoke:scaffold -- --interactive

# Kelola session state & migrasi antar-chat
npm run session:status
npm run session:export

# Cari pola arsitektur terverifikasi (35 Verified Cases)
npm run case:list
node 04-case-bank/case-bank-cli.js search redis

# Audit batas baris file kode sumber multi-stack (Hard Cap <= 1.500 baris, cegah file >= 2.000 baris)
node scripts/check-file-size.mjs --changed

# Global Personal Learning Vault (Otak kedua anti-lupa di ~/.gemini/config/learning-vault.md)
python -B skills/cognitive-mentor/scripts/learning_vault.py init
python -B skills/cognitive-mentor/scripts/learning_vault.py review
python -B skills/cognitive-mentor/scripts/learning_vault.py search "docker"

# Kalkulator Nilai Jual Deterministik (Clip Content Reward CPM, Margin SaaS, Skor ROI Fitur)
python -B skills/commercial-value-strategist/scripts/value_calc.py cpm --cpm 2.5 --target-payout 500 --clips 20 --cost-per-clip 1.5 --platform-fee-pct 10
python -B skills/commercial-value-strategist/scripts/value_calc.py saas --price 19 --api-cost 4.5 --fixed-cost 120 --users 50
python -B skills/commercial-value-strategist/scripts/value_calc.py score --feature "Brief Compliance & 3s Hook Gate" --revenue 5 --conversion 5 --differentiation 4 --effort 2
```

---

## 1. Filosofi Inti & 4 Lapisan Always-On (`00` - `03`)

### A. 4 Prinsip Dasar Tata Kelola
1. **Single Door Policy**: Cukup tulis permintaan alami; `triage-router` memilih kombinasi builder, reviewer, dan skill yang tepat.
2. **Separation of Duty (*No Self-Review*)**: Builder dilarang memvalidasi kodenya sendiri agar terbebas dari *echo-chamber hallucination*. Setiap hasil wajib lolos Reviewer domain + `tech-critic` dengan verdict eksplisit (`approved` | `rework` | `blocked-escalate`).
3. **Circuit Breaker & Constraint Locking**: `goal-tracker` mengunci keputusan di `established_constraints` agar chat panjang tidak mengalami *context drift*, sementara `deadlock-fallback-resolver` menghentikan loop revisi >= 3x untuk eskalasi ke manusia (*Human-in-the-Loop*).
4. **Local Rules Precedence (*Kedaulatan Aturan Lokal*)**: Jika proyek anak sudah punya `AGENTS.md`, `DESIGN.md`, `RULES.md`, atau `.agents/rules/` lokal, aturan lokal tetap menjadi prioritas 100%; lapisan global bersifat **additive** (melengkapi tanpa pernah menimpa).

### B. Dampak 4 Lapisan Always-On Global (Prompt AI Biasa vs. Hub Ini)

| Lapisan Always-On | Masalah di Prompt AI Biasa | Solusi Otomatis di Framework Ini |
| :--- | :--- | :--- |
| **`00` Core Guardrails & Production Hardening** ([`00-core-guardrails.md`](./rules/00-core-guardrails.md)) | AI sembarangan ubah DB, hardcode fallback angka finansial, atau URL absolut `http://` yang mati di HTTPS | Proteksi Zero-Direct-CRUD, **Zero Hardcoded Calculation (`HTTP 422`)**, **Relative-Path Anti Mixed-Content HTTPS**, timezone dinamis, & Co-Developer Guard. |
| **`01` Core Flow, File Cap & Post-Dev Recap** ([`01-workflow-discipline.md`](./rules/01-workflow-discipline.md)) | AI langsung koding, menumpuk file `>= 2.000` baris, commit campur aduk, atau hasil akhir sulit diverifikasi | Review Gate **`[CORE FLOW]`** vs **`[OPSIONAL]`**, batas `<= 1.500` baris (`check-file-size.mjs`), **Atomic Commit + Zero-Outflow**, **Docs-First / Sibling-Ref**, **Post-Dev Mermaid Recap + Scope/Parity Check**, & **Pre-Flight E2E Atlas**. |
| **`02` Personal Cognitive Mentor** ([`02-cognitive-mentor.md`](./rules/02-cognitive-mentor.md)) | AI cuma lempar kode jadi tanpa menjelaskan akar sebab sehingga developer mudah lupa | Wajib **4-Pilar Reasoning** (Apa Masalah -> Kenapa -> Bagaimana + Analogi -> Solusi + Inti Ingatan), Internet-First, uji paritas Antigravity vs Claude, & Global Learning Vault. |
| **`03` Commercial Core-Value** ([`03-commercial-value-lens.md`](./rules/03-commercial-value-lens.md)) | Fitur rapi secara kode tetapi gagal menghasilkan uang atau tekor biaya API | Wajib **Money Path** lintas 5 arketipe (Clip Content Reward CPM, SaaS Margin, E-Commerce AOV, B2B Revenue Protection, Agency ROI) + kalkulator deterministik `value_calc.py`. |

---

## 2. Arsitektur Zero-Truncation & Struktur Direktori

Framework ini menerapkan **Standar Modular Zero-Loss** agar hemat token dan bebas pemotongan konteks di semua platform:
- **`AGENTS.md` Core Router (< 18 KB) & Semua `rules/*.md` (< 24 KB)**: Menjaga **0 byte terpotong** saat dimuat otomatis oleh Antigravity/Codex/Cursor serta bebas duplikasi di `~/.gemini/config/rules/`.
- **7 Katalog Klaster (`knowledge/catalog/01..07-*.md`)**: Memecah rincian 87 skill + Matriks Keputusan per domain.
- **Trigger-Only Frontmatter `SKILL.md` (`<= 320 char`)**: Memangkas beban token awal ~61% sambil mempertahankan **100% instruksi rinci utuh** di body `SKILL.md` dan `references/`.
- **Auto-Threshold Scaling Alarm (`test-system.js` Check #8)**: Memantau otomatis kapasitas (`AGENTS.md >= 18 KB`, setiap `rules/*.md < 24 KB`, klaster `> 30 skill`, Zona Kuning `>= 28K char`, Zona Merah `>= 38K char`) agar pemecahan lanjutan terukur.

```text
.
├── AGENTS.md                        # Core Router universal (< 24 KB, 0 byte terpotong)
├── CLAUDE.md                        # Bridge auto-load untuk Claude Code
├── GEMINI.md                        # Bridge auto-load untuk Gemini CLI
├── README.md                        # Dokumentasi publik & panduan multi-platform
├── package.json                     # NPM scripts (setup, test:system, case:*, session:*, spoke:scaffold)
├── setup.js                         # Autonomous cross-OS installer
├── test-system.js                   # 8/8 sanity verification + Auto-Threshold Scaling Alarm
├── 01-roles/                        # 24 peran spesialis (4 tier) + EXPERT_PERSONAS_DNA.md (16 personas)
│   ├── orchestration/               # 5 peran (triage-router, problem-decomposer, goal-tracker, pruner, synthesis)
│   ├── builders/                    # 9 peran (backend, frontend, ui-ux, copywriter, ai, domain-retriever, ml-vision, web3, multimedia-video)
│   ├── reviewers/                   # 7 peran (qa, security, pm, business-sales, user-test, data-cross-verifier, tech-critic)
│   └── governance/                  # 3 peran (policy-schema-enforcer, deadlock-fallback-resolver, escalation-gate)
├── 02-session-state/                # Skema session state, FSM transitions, active-session.json & CLI migrasi
├── 03-pipelines/                    # Protokol hand-off, rework-loop circuit breaker & diagram pipeline
├── 04-case-bank/                    # 35 verified production cases (dual-approval) + case-bank-cli.js
├── 05-spoke-template/               # Starter pack .agents/ untuk proyek anak
├── rules/                           # 14 aturan modular (00..03 always-on + 10..50 domain)
├── workflows/                       # 10 SOP operasional (task-review, post-dev-qa, add-new-skill, dll.)
├── knowledge/                       # 16 blueprints + catalog/01..07-*.md (katalog modular 87 skill)
├── skills/                          # 87 skill terstruktur (SKILL.md + references/ + scripts/)
├── scripts/                         # sync-global-and-spoke.js (--target), scaffold-spoke.js, check-file-size.mjs, qa-kernel.php
└── .agents/                         # Mirror internal sinkronisasi hub (rules, workflows, knowledge, skills, stubs)
```

---

## 3. Matriks Klasifikasi 24 Peran & 16 Expert Personas DNA

### 3.1. Matriks Lengkap 24 Peran (Total 24 Roles di `01-roles/`)

| Tier | Kelompok | Agent | Mandat Utama | Output Utama |
| :--- | :--- | :--- | :--- | :--- |
| **General** | Orchestration | `triage-router` | Mengurai intensi pengguna & rute kompleksitas (*Single Door*) | Route Plan & Complexity Tier |
| | Orchestration | `problem-decomposer` | Membagi gol besar menjadi sub-tugas atomik berdependensi | Subtask Execution Graph |
| | Orchestration | `goal-tracker` | Mengawal progres & mengunci keputusan (`established_constraints`) | Updated `session-state.json` |
| | Orchestration | `context-state-pruner` | Memangkas noise konteks panjang tanpa menghilangkan fakta | Compressed Context & Prune Log |
| | Orchestration | `synthesis-voice` | Menggabungkan output multi-agen jadi jawaban padu 4-Pilar | Final Response + Memory Anchor |
| **Specific** | Builder | `backend-engineer` | Logika server, arsitektur 4-layer, skema DB, API, Redis lock | Backend Spec & Code Blocks |
| | Builder | `frontend-engineer` | Antarmuka Next.js/Vue/Nuxt, Tailwind, animasi, & WebGL 3D | Component Code & Styling |
| | Builder | `ui-ux-designer` | Hierarki visual, wireframe ASCII, ergonomi, & Design DNA | Interaction & Layout Spec |
| | Builder | `copywriter` | Nada bicara humanis, UX microcopy, CTA bebas AI slop | Copy Deck & Localization Map |
| | Builder | `ai-engineer` | Desain prompt, token budget, skema JSON tool-calling, guard | Prompt Artifacts & Schemas |
| | Builder | `domain-retriever` | Penarikan fakta mentah kode/docs/RAG via `graphify` tanpa bias | Structured Raw Facts |
| | Builder | `ml-vision-engineer` | ML, Deep Learning, Computer Vision, YOLO, ONNX & WebGPU | Trained Models & Inference Code |
| | Builder | `web3-blockchain-architect` | Solana Web3.js/Anchor pure client-side, anti-hydration, RPC fallback | Non-Custodial Web3 Architecture |
| | Builder | `multimedia-video-engineer` | Produksi video 9:16, 3s Hook, timeline milidetik, audio & SFX | Verified Video/Audio Pipelines |
| **Specific** | Reviewer | `qa-engineer` | Uji fungsional, skenario ekstrem, race condition, Playwright E2E | QA Test Matrix & Verdict |
| | Reviewer | `security-engineer` | Threat modeling, OWASP Top 10, RBAC/IDOR, sanitasi & secret scan | Security Audit & Verdict |
| | Reviewer | `product-manager` | Keselarasan PRD, prioritas MVP, & deteksi *scope creep* | Product Alignment & Verdict |
| | Reviewer | `business-sales-manager` | 5 arketipe mesin uang, *Money Path*, CPM payout, & unit economics | Commercial Viability & Verdict |
| | Reviewer | `user-test-professional` | Heuristik usability Nielsen Norman, WCAG AA, & friksi pengguna | Usability Report & Verdict |
| | Reviewer | `data-cross-verifier` | Verifikasi angka, sitasi, rumus kalkulasi, & anti data fiktif | Data Audit & Verdict |
| | Reviewer | `tech-critic` | Devil's Advocate: deteksi logical fallacy, bias, & halusinasi | Critique Report & Final Verdict |
| **Governance** | Gate | `policy-schema-enforcer` | Validasi skema JSON/YAML, Delivery Gate 4-Blok, & batas token | Compliance Badge / Rejection |
| | Gate | `deadlock-fallback-resolver` | Memutus loop revisi berulang (*circuit breaker* maks 3 putaran) | Circuit Break / Fallback Route |
| | Gate | `escalation-gate` | Menahan aksi destruktif/berisiko untuk izin manusia (HITL) | Escalation Ticket (HITL) |

---

### 3.2. DNA 16 Expert Personas Kelas Dunia (World-Class Mental Models)

Untuk mengeliminasi respon generik (*AI slop*) dan menjamin ketajaman penalaran pada setiap keputusan teknis maupun bisnis, agen diperkuat oleh **16 Expert Personas & Model Mental** kelas dunia:

| Layer | Role Terkait | Expert Persona | Model Mental & Prinsip Inti |
| :--- | :--- | :--- | :--- |
| **Strategy** | `product-manager`, `triage-router` | **Jeff Bezos** | *Working Backwards PR/FAQ, Customer Obsession, Day 1 Mindset, Two-Way Doors* |
| | `backend-engineer` | **Werner Vogels** | *Design for Failure (Everything Fails All The Time), API-First, Asynchronous Resilience* |
| | `tech-critic`, `security-engineer` | **Charlie Munger** | *Inversion (Pre-Mortem), Checklist Bias Kognitif, Anti-Fallacy & Steelmanning* |
| **Product** | `ui-ux-designer`, `user-test-professional` | **Don Norman** | *Affordance, Signifiers, Conceptual Mental Models, Blame Design Not User* |
| | `frontend-engineer`, `ui-ux-designer` | **Matias Duarte** | *Material Metaphor, Typography-First, Meaningful Motion, Elevation Physics* |
| | `ui-ux-designer`, `frontend-engineer` | **Alan Cooper** | *Goal-Directed Design, Persona Scenarios, Frictionless Flow, Excise Removal* |
| **Engineering** | `backend-engineer`, `frontend-engineer` | **DHH** | *Convention over Configuration, The Majestic Monolith, Conceptual Compression* |
| | `qa-engineer` | **James Bach** | *Exploratory Testing, Testing is Not Checking, Boundary & Concurrency Stressing* |
| | `policy-schema-enforcer`, DevOps | **Kelsey Hightower** | *Automation First, Zero-Magic Reliability, Idempotency, Explicit Contracts* |
| **Web3** | `web3-blockchain-architect` | **Anatoly Yakovenko** | *High-Throughput Concurrency, Proof of History, Zero-Latency Pure Client-Side* |
| **Multimedia** | `multimedia-video-engineer` | **MKBHD & Casey Neistat** | *The 3-Second Hook, Millisecond Audio-Visual Pacing, Retention Storytelling* |
| **Business** | `copywriter`, `product-manager` | **Seth Godin** | *The Purple Cow, Permission Marketing, Smallest Viable Audience, Specific Copy* |
| | `problem-decomposer`, `goal-tracker`, `triage-router` | **Paul Graham** | *Do Things That Don't Scale, Ramen Profitability, Relentless Execution* |
| | `business-sales-manager` | **Aaron Ross** | *Predictable Revenue, Repeatable Conversion Funnels, Outbound Specialization* |
| | `business-sales-manager`, `product-manager` | **Patrick Campbell** | *Value-Based Pricing, Unit Economics (Margin & LTV/CAC), Churn Defense* |
| **Intelligence** | `domain-retriever`, `triage-router` | **Ben Thompson** | *Aggregation Theory, Value Chain Clarity, Evidence-First Moat Analysis* |

> **Panduan Lengkap & Pertanyaan Uji Asam (*Acid Test*)**: Pelajari profil mendalam seluruh 16 tokoh di [`01-roles/EXPERT_PERSONAS_DNA.md`](./01-roles/EXPERT_PERSONAS_DNA.md).

---

## 4. Alur Siklus Hidup OODA & Review Gate

```text
[User Input]
     |
     v
[Triage Router] ---> [Problem Decomposer] ---> [Goal Tracker: Lock Constraints]
                                                       |
                                                       v
         [Review Gate: Core Flow vs Edge-Case + Commercial Value + HITL Approval]
                                                       |
                                                       v
                                           [Builder Swarm Execution]
                                                       |
                                                       v
                                           [Domain Reviewer Swarm]
                                                       |
                                       +---------------+---------------+
                                   (rework)                        (approved)
                                       |                               |
                                       v                               v
                          [Builder Fixes Issue]               [Tech Critic Agent]
                          (max 3x Circuit Breaker)                     |
                                                                       v
                                                          [Policy & Delivery Gate]
                                                                       |
                                                                       v
                                                     [Synthesis Voice (4-Pillar)]
                                                                       |
                                                                       v
                                                                [User Output]
```

---

## 5. Ekosistem 87 Skill Terdaftar (7 Klaster Modular)

Seluruh **87 skill** menggunakan *progressive disclosure* (frontmatter trigger `<= 320 char` + instruksi penuh di body & `references/`) dan dikelompokkan ke dalam **7 berkas katalog modular** lengkap dengan **Matriks Keputusan (*Zero-Overlap Routing*)**:

| Klaster | Jml | Skill Kunci di Dalam Klaster | Katalog Lengkap & Matriks Keputusan |
| :--- | :-: | :--- | :--- |
| **01. Video, Motion, Audio/TTS & Sosial** | 26 | `hyperframes`, `herk-edit-kit`, `ffmpeg-skill`, `earshot`, `voxcpm`, `audio8-tts`, `instagram-agent`, `lemo-opuscar`, `brief2mp4`, `motionmaxxing`, `remocn`, `reelmimic`, `motlab`, `motlab-assets`, `openmotion`, `showtime`, `hypit`, `video-shotcraft`, `shot-director`, `still-to-film`, `rea-video`, `make-an-anime`, `mocha`, `code-animation-prompts`, `motion-video-production`, `motion-design-skill` | [`knowledge/catalog/01-video-motion-audio.md`](./knowledge/catalog/01-video-motion-audio.md) |
| **02. 3D WebGL, Three.js, Diorama & Game** | 15 | `3d-configurator-simulator`, `diorama`, `teardown`, `ohmygame-studio`, `pixelfx`, + 10 modul `threejs-*` (`fundamentals`, `geometry`, `materials`, `lighting`, `textures`, `animation`, `loaders`, `shaders`, `postprocessing`, `interaction`) | [`knowledge/catalog/02-3d-webgl-game.md`](./knowledge/catalog/02-3d-webgl-game.md) |
| **03. UI Systems, Animasi Web & Brand** | 14 | `shadcn-ui`, `untitled-ui`, `magic-ui`, `21st-dev`, `react-bits`, `animate-ui`, `motion`, `animejs`, `logo-design`, `design-dna`, `paint`, `cast`, `posewear`, `_jutsu` | [`knowledge/catalog/03-ui-animation-brand.md`](./knowledge/catalog/03-ui-animation-brand.md) |
| **04. Core Fullstack, DB, Security & QA** | 11 | `backend`, `frontend`, `database-architect`, `supabase`, `defensive-security-review`, `pm`, `qa`, `playwright`, `playwright-skill`, `excel-export`, `webbrain` | [`knowledge/catalog/04-core-fullstack-db-qa.md`](./knowledge/catalog/04-core-fullstack-db-qa.md) |
| **05. AI Media/LLM, Diagram & Observability** | 9 | `archify`, `stack-diagram`, `graphify`, `ml-vision`, `comfyui`, `edge0`, `unlimited-svg`, `clipy`, `habblaud` | [`knowledge/catalog/05-ai-diagrams-observability.md`](./knowledge/catalog/05-ai-diagrams-observability.md) |
| **06. Anti-Slop Quality & UI Makeover** | 7 | `antislop`, `antislop-ui`, `antislop-copywriting`, `antislop-human`, `antislop-layoutmobile`, `antislop-code`, `unslop` | [`knowledge/catalog/06-antislop-quality.md`](./knowledge/catalog/06-antislop-quality.md) |
| **07. Governance, Mentor & Commercial** | 5 | `agentic-ai`, `goal-tracker`, `tech-critic`, `cognitive-mentor`, `commercial-value-strategist` | [`knowledge/catalog/07-governance-mentor-commercial.md`](./knowledge/catalog/07-governance-mentor-commercial.md) |

### Contoh Kombinasi Paket Cepat per Jenis Proyek
- **Clip Content Reward / Video Campaign CPM**: `herk-edit-kit` + `ffmpeg-skill` + `hyperframes` + `earshot` + `voxcpm` + `instagram-agent` + `commercial-value-strategist`.
- **SaaS Fullstack Modern (Next.js + Supabase)**: `pm` + `frontend` + `backend` + `database-architect` + `supabase` + `shadcn-ui` + `antislop` + `unslop` + `playwright` + `commercial-value-strategist`.
- **Enterprise B2B / ERP / Laravel + MySQL**: `backend` + `database-architect` + `excel-export` + `defensive-security-review` + `qa` + `playwright` + `cognitive-mentor`.
- **3D Interactive / Diorama / Game Studio**: `diorama` / `teardown` / `3d-configurator-simulator` + `threejs-*` + `earshot` + `pixelfx` + `ohmygame-studio`.

> **Daftar Induk 43 Repo Upstream**: Seluruh alamat GitHub resmi, lisensi, mode penyimpanan Hybrid (`~/`) vs Embedded vs On-Demand, dan perintah instalasi penuh tercatat di [`knowledge/upstream-repos-registry.md`](./knowledge/upstream-repos-registry.md).

---

## 6. Hub-and-Spoke Child Project Scaffolding (`npm run spoke:scaffold`)

Ingin menerapkan framework ini ke proyek baru atau proyek eksisting tanpa menyalin 87 folder skill secara manual? Gunakan scaffolder otonom:

```bash
# Mode interaktif (memilih tipe proyek, database, arsitektur, & alur Git)
npm run spoke:scaffold -- --interactive

# Mode CLI langsung
node scripts/scaffold-spoke.js --target ../my-saas --name my-saas --type nextjs --db supabase --git-autopush no
```

**10 Preset Domain Siap Pakai (`scripts/scaffold-spoke.js`)**:
`web3-solana` | `laravel` | `nextjs` | `video-ai` | `video-studio` | `3d-diorama` | `game-studio` | `ai-agent-ops` | `service-pos` | `general`

Setiap proyek anak mendapat `.agents/session-state.json` dengan daftar `adopted_skills` terarah (anti *Passive Skill Syndrome*) dan tunduk 100% pada aturan lokalnya. Detail lengkap di [`knowledge/hub-and-spoke-sync.md`](./knowledge/hub-and-spoke-sync.md) dan [`knowledge/spoke-adoption-guide.md`](./knowledge/spoke-adoption-guide.md).

---

## 7. Manajemen State Sesi & Migrasi Antar-Chat (`02-session-state/`)

Untuk menjaga kontinuitas keputusan di percakapan panjang maupun saat berpindah jendela chat:
- **`active-session.json` & `schema.yaml`**: Mengunci `primary_goal`, `locked_constraints`, `adopted_skills`, dan progres `subtasks`.
- **CLI Snapshot**: `npm run session:status`, `npm run session:export`, dan `node 02-session-state/session-manager.js import --file ./session-snapshot.json`.
- **Panduan**: [`02-session-state/cross-project-handoff.md`](./02-session-state/cross-project-handoff.md) & [`02-session-state/state-transitions.md`](./02-session-state/state-transitions.md).

---

## 8. Basis Pengetahuan Terverifikasi & Case-Bank (`04-case-bank/`)

Case-Bank menyimpan **35 Verified Cases** (pola produksi teruji + *anti-patterns* yang hanya dipromosikan melalui **Dual-Approval** independen `qa-engineer` + `tech-critic`):

| Kategori Kasus | Sorotan Pola Produksi Terverifikasi (Total 35 Cases) |
| :--- | :--- |
| **Governance & Multi-Agent** | Single Door Triage Routing, No Self-Review Anti-Hallucination, Goal Tracker Anti-Drift, Circuit Breaker Rework Loop (max 3x), Cross-Device Bootstrap, Relative Path Portability |
| **Security & Concurrency** | HttpOnly SameSite=Strict Auth, Larangan Hardcoded Secrets, Soft-Delete Credential Regeneration, Redis Atomic Lock Lua Script & Beacon Teardown, Resilient WebSocket Jittered Backoff |
| **Database, Ledger & Reporting** | Financial Ledger Request vs Disbursement, PostgreSQL Index & Enum Type Deduction, BOM HPP Sync, Cross-DB Settlement FastExcel Streaming Anti-OOM, Production SQL Dump Sync, UTF-8 BOM CSV |
| **Frontend, E-Commerce & Web3** | Single Unified Table DataTables, COD & Member Order Scoping Anti-Fraud, Storefront Copywriting Anti-Slop, React Uncontrolled Input Fix, Pure Client-Side Web3 Anti-Hydration Mismatch |
| **3D, ML, Diagram & Video** | 3D Draco Prosthesis Configurator, Hybrid FastAPI vs ONNX WebGPU ML Pipeline, Millisecond Shorts Retention Timeline, `motlab`/`motlab-assets` Code-as-Video, `archify` Explainers, `stack-diagram` Cloud Topology |

Jalankan `npm run case:list` atau buka [`04-case-bank/index.json`](./04-case-bank/index.json) untuk melihat seluruh 35 kasus, serta [`knowledge/bug-cases.md`](./knowledge/bug-cases.md) untuk 46 studi kasus bug produksi.

---

## 9. Peta Rules (14), Workflows (10), Knowledge (16 + 7) & Stubs

1. **Enterprise Rules ([`rules/`](./rules/))**:
   - **Always-On Core (4)**: `00-core-guardrails.md`, `01-workflow-discipline.md`, `02-cognitive-mentor.md`, `03-commercial-value-lens.md`.
   - **Domain Engineering (10)**: `10-architecture.md`, `11-structure-routing.md`, `20-database.md`, `21-database-reasoning.md`, `30-ui-frontend.md`, `30-ui-component-reasoning.md`, `31-ui-reports.md`, `32-visual-first-engineering.md`, `40-security-rbac.md`, `50-report-export.md`.
2. **Standard Operating Workflows ([`workflows/`](./workflows/))**:
   - `task-review-protocol.md` (7 Pilar + `3A` Matriks Target + `3B` Core Flow/Edge-Case), `post-dev-qa.md`, `new-module.md`, `new-prd-feature.md`, `new-report.md`, `add-db-column.md`, `fix-403.md`, `multi-device-collaboration.md`, `playwright-testing.md`, `add-new-skill.md` (SOP tambah skill + Auto-Threshold Scaling Alarm).
3. **Knowledge Blueprints ([`knowledge/`](./knowledge/))**:
   - `catalog/01..07-*.md` (7 klaster modular 87 skill), `upstream-repos-registry.md`, `commercial-value-playbooks.md`, `personal-learning-vault-template.md`, `saas-agentic-office-blueprint.md`, `skill-modernization-tracker.md`, `hub-and-spoke-sync.md`, `spoke-adoption-guide.md`, `team-alignment-framework.md`, `stored-procedures-and-views.md`, `financial-ledger-transactions.md`, `web3-client-architecture.md`, `video-retention-engineering.md`, `production-db-sync.md`, `payment-logistics-integrations.md`, `bug-cases.md`, & `README.md`.
4. **Scaffolding Stubs & Navigasi Lokal**:
   - [`.agents/stubs/`](./.agents/stubs/) (`controller.stub`, `service.stub`, `repository.stub`) dan [`.agents/README.md`](./.agents/README.md).

---

## 10. Lisensi

Kerangka orkestrasi inti ini dilisensikan di bawah [MIT License](./LICENSE) &copy; 2026 Ahmad Arif. Untuk skill pihak ketiga yang bersumber dari repositori eksternal, setiap paket tetap mengikuti lisensi upstream masing-masing sebagaimana didokumentasikan secara transparan pada [`knowledge/upstream-repos-registry.md`](./knowledge/upstream-repos-registry.md).
