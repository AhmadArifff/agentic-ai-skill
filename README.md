# Agentic AI: Multi-Agent Orchestration & Governance Master Hub

Sistem arsitektur multi-agen terdistribusi berbasis siklus **OODA (Observe -> Orient -> Decide -> Act)** dengan pemisahan peran tegas (*Separation of Duty*) antara pelaksana (**Builder**) dan penguji (**Reviewer**), dilengkapi 4 lapisan aturan always-on, katalog modular **86 Skills**, **24 Roles**, **16 Expert Personas**, memori jangka panjang terverifikasi (**35 Verified Cases**), dan mesin sinkronisasi **Hub-and-Spoke** lintas proyek (Antigravity, Claude Code, Codex, dan Cursor).

---

## Ringkasan Ekosistem Saat Ini (Live Verified)

| Komponen | Jumlah | Keterangan & Single Source of Truth |
| :--- | :---: | :--- |
| **Skill Terdaftar** | **86 Skills** | 42 repo GitHub/open-source ([upstream-repos-registry.md](./knowledge/upstream-repos-registry.md)) + 44 bawaan hub; terpecah dalam **7 klaster modular** ([knowledge/catalog/](./knowledge/catalog/)) |
| **Hirarki Peran** | **24 Roles** | 4 tier (`5 Orchestration`, `9 Builders`, `7 Reviewers`, `3 Governance`) didukung **16 Expert Personas** ([EXPERT_PERSONAS_DNA.md](./01-roles/EXPERT_PERSONAS_DNA.md)) |
| **Aturan Tata Kelola** | **14 Rules** | 4 pilar always-on (`00` Guardrails, `01` Core Flow/Edge-Case, `02` Cognitive Mentor, `03` Commercial Core-Value) + 10 aturan domain (`10`..`50`) |
| **Prosedur & Blueprint** | **10 Workflows + 16 Knowledge** | Review Gate, Post-Dev QA, Add-New-Skill + Auto-Threshold Scaling Alarm, & blueprint enterprise |
| **Memori Organisasi** | **35 Verified Cases** | Dual-approval (`qa-engineer` + `tech-critic`) di [`04-case-bank/`](./04-case-bank/) + 46 kasus bug di [`knowledge/bug-cases.md`](./knowledge/bug-cases.md) |
| **Child Spoke Scaffolder** | **10 Presets** | Generator otomatis `.agents/` proyek anak (`npm run spoke:scaffold`) dengan 176 referensi skill tervalidasi |
| **Kesiapan Konteks** | **0 Byte Terpotong** | `AGENTS.md` Core Router (< 24 KB Antigravity cap) + frontmatter `SKILL.md <= 320 char` + `npm run test:system` **8/8 PASS** |

---

## Quick Start & Perintah Operasional Utama

### 1. Setup di Perangkat Baru (Windows, macOS, Linux)
```bash
# 1. Clone Master Hub
git clone https://github.com/AhmadArifff/agentic-ai-skill.git
cd agentic-ai-skill

# 2. Instal dependensi otonom skill inti
npm run setup

# 3. Sinkronisasi 3-arah (root <-> .agents/ <-> ~/.gemini/config/ & 05-spoke-template/)
node scripts/sync-global-and-spoke.js

# 4. Verifikasi kesehatan sistem (8/8 checks + Auto-Threshold Scaling Alarm)
npm run test:system
npm run case:validate
```

### 2. Perintah Harian & Utility CLI
```bash
# Buat starter pack .agents/ untuk proyek anak baru (10 preset domain)
npm run spoke:scaffold -- --interactive

# Manajemen state sesi & migrasi antar-chat
npm run session:status
npm run session:export

# Cari & daftar kasus produksi terverifikasi (Case-Bank)
npm run case:list
node 04-case-bank/case-bank-cli.js search redis

# Global Personal Learning Vault (Anti-Lupa lintas proyek di ~/.gemini/config/learning-vault.md)
python -B skills/cognitive-mentor/scripts/learning_vault.py review
python -B skills/cognitive-mentor/scripts/learning_vault.py search "docker"

# Kalkulator Nilai Jual Deterministik (Clip Content Reward CPM, Margin SaaS, Skor ROI Fitur)
python -B skills/commercial-value-strategist/scripts/value_calc.py cpm --cpm 2.5 --target-payout 500 --clips 20 --cost-per-clip 1.5 --platform-fee-pct 10
python -B skills/commercial-value-strategist/scripts/value_calc.py saas --price 19 --api-cost 4.5 --fixed-cost 120 --users 50
python -B skills/commercial-value-strategist/scripts/value_calc.py score --feature "Brief Compliance & 3s Hook Gate" --revenue 5 --conversion 5 --differentiation 4 --effort 2
```

---

## 1. Filosofi Inti & 4 Pilar Always-On

### A. Prinsip Tata Kelola Multi-Agen
1. **Single Door Policy**: Pengguna cukup memberi instruksi alami; `triage-router` mengorkestrasi agen spesialis di latar belakang.
2. **Separation of Duty (No Self-Review)**: Builder tidak boleh memvalidasi kodenya sendiri. Setiap artefak diuji independen oleh Reviewer domain dan `tech-critic` guna mencegah *echo-chamber hallucination*.
3. **Explicit Reviewer Verdict & Circuit Breaker**: Setiap review menghasilkan `approved`, `rework`, atau `blocked-escalate`. Jika revisi berulang >= 3 kali, `deadlock-fallback-resolver` menghentikan loop dan meminta keputusan manusia (*Human-in-the-Loop*).
4. **Local Rules Precedence (*Kedaulatan Aturan Lokal*)**: Jika proyek anak (misal `adminShuttleV3`) memiliki `AGENTS.md`, `DESIGN.md`, `RULES.md`, atau `.agents/rules/` lokal, aturan lokal tersebut selalu menang 100%; lapisan global bersifat **additive** (melengkapi tanpa menimpa).

### B. 4 Lapisan Aturan Always-On Global (`00` - `03`)
Semua proyek (lama maupun baru) otomatis mewarisi 4 fondasi ini melalui [`AGENTS.md`](./AGENTS.md) (< 24 KB, 0 truncation):
- **`00` Core Guardrails** ([`rules/00-core-guardrails.md`](./rules/00-core-guardrails.md)): Kepatuhan skema DB, Zero-Direct-CRUD phpMyAdmin, isolasi kredensial, Co-Developer Non-Regression Guard, & timezone dinamis.
- **`01` Workflow Discipline & Core Flow vs. Edge-Case** ([`rules/01-workflow-discipline.md`](./rules/01-workflow-discipline.md)): Review Gate wajib sebelum koding, pemisahan **`[CORE FLOW]`** vs **`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`**, Simulasi Uji Dampak Data (*read-only*), Matriks Target Perubahan, eliminasi dead code, & pencatatan bug.
- **`02` Personal Cognitive Mentor** ([`rules/02-cognitive-mentor.md`](./rules/02-cognitive-mentor.md)): Penalaran **4-Pilar** (Apa Masalah -> Kenapa -> Bagaimana + Analogi -> Solusi + Inti Ingatan anti-lupa), Anti-Bloat Guard, riset Internet-First, uji paritas jujur Antigravity vs Claude, & otak kedua global (`~/.gemini/config/learning-vault.md`).
- **`03` Commercial Core-Value & Money-Path** ([`rules/03-commercial-value-lens.md`](./rules/03-commercial-value-lens.md)): Kompas nilai jual lintas 5 arketipe mesin uang (*Clip Content Reward / CPM Campaign Payout*, *SaaS Margin*, *E-Commerce/POS AOV*, *B2B Revenue Protection*, & *Agency ROI*) lengkap dengan pagar anti-over-monetization & anti-angka fiktif.

---

## 2. Arsitektur Zero-Truncation & Struktur Direktori

Agar efisien untuk jendela konteks AI dan skalabel hingga 150+ skill, hub menerapkan **Standar Modular Zero-Loss**:
- **`AGENTS.md` (< 20 KB, batas keras 24 KB)**: Berfungsi murni sebagai Core Router (0 byte terpotong).
- **`knowledge/catalog/01..07-*.md`**: Memecah rincian 86 skill + Matriks Keputusan per klaster domain.
- **Trigger-Only Frontmatter `SKILL.md` (`<= 320 char`)**: Hemat ~61% token di awal sesi tanpa menghapus 1 byte pun instruksi di isi body `SKILL.md` dan `references/`.
- **Auto-Threshold Scaling Alarm (`test-system.js` Check #8)**: Memantau otomatis batas `AGENTS.md >= 18 KB`, kepadatan `> 30 skill/klaster`, dan zona beban frontmatter (`GREEN` / `YELLOW >= 28K ch` / `RED >= 38K ch`).

```text
.
├── AGENTS.md                        # Core Router auto-load (< 24 KB, 0 byte terpotong)
├── README.md                        # Dokumentasi induk repositori
├── package.json                     # NPM scripts (setup, test:system, case:*, session:*, spoke:scaffold)
├── setup.js                         # Autonomous setup runner lintas OS
├── test-system.js                   # Suite verifikasi kesehatan 8/8 + Auto-Threshold Scaling Alarm
├── 01-roles/                        # 24 peran spesialis (4 tier) + EXPERT_PERSONAS_DNA.md (16 personas)
│   ├── orchestration/               # 5 peran (triage-router, problem-decomposer, goal-tracker, pruner, synthesis)
│   ├── builders/                    # 9 peran (backend, frontend, ui-ux, copywriter, ai, domain-retriever, ml-vision, web3, multimedia-video)
│   ├── reviewers/                   # 7 peran (qa, security, pm, business-sales, user-test, data-cross-verifier, tech-critic)
│   └── governance/                  # 3 peran (policy-schema-enforcer, deadlock-fallback-resolver, escalation-gate)
├── 02-session-state/                # Schema, FSM transitions, active-session.json & cross-project handoff CLI
├── 03-pipelines/                    # Hand-off protocol, rework-loop spec & pipeline Mermaid flow
├── 04-case-bank/                    # 35 verified production cases (dual-approval) + case-bank-cli.js
├── 05-spoke-template/               # Template starter pack .agents/ untuk proyek anak
├── rules/                           # 14 aturan modular (00..03 always-on + 10..50 domain)
├── workflows/                       # 10 SOP operasional (task-review, post-dev-qa, add-new-skill, dll.)
├── knowledge/                       # 16 blueprints + catalog/01..07-*.md (katalog modular 86 skill)
├── skills/                          # 86 skill terstruktur (SKILL.md + references/ + scripts/)
├── scripts/                         # sync-global-and-spoke.js, scaffold-spoke.js, qa-kernel.php
└── .agents/                         # Mirror internal sinkronisasi hub (rules, workflows, knowledge, skills, stubs)
```

---

## 3. Matriks 24 Peran & 16 Expert Personas DNA

### A. 4-Tier Hirarki Peran (`01-roles/`)

| Tier | Direktori | Daftar Peran (Total 24 Roles) | Mandat Utama |
| :--- | :--- | :--- | :--- |
| **Generalist** | `orchestration/` (5) | `triage-router`, `problem-decomposer`, `goal-tracker`, `context-state-pruner`, `synthesis-voice` | Single Door routing, dekomposisi sub-tugas, kunci `established_constraints`, kompaksi konteks, & sintesis 4-Pilar |
| **Specific (Builder)** | `builders/` (9) | `backend-engineer`, `frontend-engineer`, `ui-ux-designer`, `copywriter`, `ai-engineer`, `domain-retriever`, `ml-vision-engineer`, `web3-blockchain-architect`, `multimedia-video-engineer` | Eksekusi kode fullstack/DB, UI/3D WebGL, copywriting, AI/RAG (`graphify`), ML/YOLO/ONNX, Solana Web3, & produksi video/audio |
| **Specific (Reviewer)** | `reviewers/` (7) | `qa-engineer`, `security-engineer`, `product-manager`, `business-sales-manager`, `user-test-professional`, `data-cross-verifier`, `tech-critic` | Pengujian independen (No Self-Review): QA/E2E, OWASP/RBAC, PRD alignment, 5 arketipe nilai jual, WCAG AA, verifikasi fakta, & Devil's Advocate |
| **Governance** | `governance/` (3) | `policy-schema-enforcer`, `deadlock-fallback-resolver`, `escalation-gate` | Validasi skema & Mandatory Delivery Gate 4-Blok, pemutus loop revisi >= 3x, & persetujuan manusia (HITL) |

### B. 16 Expert Personas DNA ([`01-roles/EXPERT_PERSONAS_DNA.md`](./01-roles/EXPERT_PERSONAS_DNA.md))
- **Strategy & Governance**: **Jeff Bezos** (*Working Backwards PR/FAQ*), **Werner Vogels** (*Design for Failure*), **Charlie Munger** (*Inversion & Pre-Mortem*), **Kelsey Hightower** (*Automation First, Zero-Magic*).
- **Product & UI/UX**: **Don Norman** (*Affordance & Mental Models*), **Matias Duarte** (*Material Metaphor*), **Alan Cooper** (*Goal-Directed Design*).
- **Engineering, Web3 & Multimedia**: **DHH** (*Majestic Monolith*), **James Bach** (*Exploratory Testing*), **Anatoly Yakovenko** (*High-Throughput Solana Web3*), **MKBHD & Casey Neistat** (*3-Second Hook & Retention Pacing*).
- **Business & Intelligence**: **Seth Godin** (*Purple Cow*), **Paul Graham** (*Relentless Execution*), **Aaron Ross** (*Predictable Revenue*), **Patrick Campbell** (*Value-Based Pricing & Unit Economics*), **Ben Thompson** (*Aggregation Theory*).

---

## 4. Alur Siklus Hidup OODA & Review Gate

```text
[User Input]
     |
     v
[Triage Router] ---> [Problem Decomposer] ---> [Goal Tracker: Lock Constraints]
                                                       |
                                                       v
               [Review Gate: Core Flow vs Edge-Case + Commercial Value + Approval]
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

## 5. Ekosistem 86 Skill Terdaftar (7 Klaster Modular)

Seluruh **86 skill** disinkronkan 3-arah (`skills/`, `.agents/skills/`, dan `~/.gemini/config/skills/`) serta dikelompokkan dalam **7 berkas katalog modular** lengkap dengan Matriks Keputusan (*Zero-Overlap Routing*):

| Klaster | Jml | Skill Kunci | Katalog Lengkap & Matriks Keputusan |
| :--- | :-: | :--- | :--- |
| **01. Video, Motion, Audio/TTS & Sosial** | 26 | `hyperframes`, `herk-edit-kit`, `ffmpeg-skill`, `earshot`, `voxcpm`, `audio8-tts`, `instagram-agent`, `lemo-opuscar`, `brief2mp4`, `motionmaxxing`, `remocn`, `reelmimic`, `motlab`, `motlab-assets`, `openmotion`, `showtime`, `hypit`, `video-shotcraft`, `shot-director`, `still-to-film`, `rea-video`, `make-an-anime`, `mocha`, `code-animation-prompts`, `motion-video-production`, `motion-design-skill` | [`knowledge/catalog/01-video-motion-audio.md`](./knowledge/catalog/01-video-motion-audio.md) |
| **02. 3D WebGL, Three.js, Diorama & Game** | 15 | `3d-configurator-simulator`, `diorama`, `teardown`, `ohmygame-studio`, `pixelfx`, + 10 modul `threejs-*` (`fundamentals`, `geometry`, `materials`, `lighting`, `textures`, `animation`, `loaders`, `shaders`, `postprocessing`, `interaction`) | [`knowledge/catalog/02-3d-webgl-game.md`](./knowledge/catalog/02-3d-webgl-game.md) |
| **03. UI Systems, Animasi Web & Brand** | 14 | `shadcn-ui`, `untitled-ui`, `magic-ui`, `21st-dev`, `react-bits`, `animate-ui`, `motion`, `animejs`, `logo-design`, `design-dna`, `paint`, `cast`, `posewear`, `_jutsu` | [`knowledge/catalog/03-ui-animation-brand.md`](./knowledge/catalog/03-ui-animation-brand.md) |
| **04. Core Fullstack, DB, Security & QA** | 11 | `backend`, `frontend`, `database-architect`, `supabase`, `defensive-security-review`, `pm`, `qa`, `playwright`, `playwright-skill`, `excel-export`, `webbrain` | [`knowledge/catalog/04-core-fullstack-db-qa.md`](./knowledge/catalog/04-core-fullstack-db-qa.md) |
| **05. AI Media/LLM, Diagram & Observability** | 8 | `archify`, `stack-diagram`, `graphify`, `ml-vision`, `comfyui`, `edge0`, `clipy`, `habblaud` | [`knowledge/catalog/05-ai-diagrams-observability.md`](./knowledge/catalog/05-ai-diagrams-observability.md) |
| **06. Anti-Slop Quality & UI Makeover** | 7 | `antislop`, `antislop-ui`, `antislop-copywriting`, `antislop-human`, `antislop-layoutmobile`, `antislop-code`, `unslop` | [`knowledge/catalog/06-antislop-quality.md`](./knowledge/catalog/06-antislop-quality.md) |
| **07. Governance, Mentor & Commercial** | 5 | `agentic-ai`, `goal-tracker`, `tech-critic`, `cognitive-mentor`, `commercial-value-strategist` | [`knowledge/catalog/07-governance-mentor-commercial.md`](./knowledge/catalog/07-governance-mentor-commercial.md) |

> **Daftar Repo Upstream Permanen**: Seluruh 42 repositori GitHub/open-source upstream (URL resmi, lisensi, mode penyimpanan Hybrid `~/` vs Embedded vs On-Demand, dan perintah `git clone`/install penuh) tercatat di [`knowledge/upstream-repos-registry.md`](./knowledge/upstream-repos-registry.md).

---

## 6. Hub-and-Spoke Child Project Scaffolding & Cross-Device Onboarding

Gunakan mesin scaffolder otomatis untuk memasang `.agents/` terarah pada proyek baru (*Child Spoke*) lengkap dengan `session-state.json`, `adopted_skills` (anti *Passive Skill Syndrome*), dan aturan lokal:

```bash
# Mode interaktif (rekomendasi)
npm run spoke:scaffold -- --interactive

# Contoh mode CLI langsung
node scripts/scaffold-spoke.js --target ../my-saas --name my-saas --type nextjs --db supabase --git-autopush no
```

**10 Preset Domain Tervalidasi (`scripts/scaffold-spoke.js`)**:
`web3-solana` | `laravel` | `nextjs` | `video-ai` | `video-studio` | `3d-diorama` | `game-studio` | `ai-agent-ops` | `service-pos` | `general`

Panduan lengkap adopsi dan sinkronisasi multi-proyek tersedia di [`knowledge/hub-and-spoke-sync.md`](./knowledge/hub-and-spoke-sync.md) dan [`knowledge/spoke-adoption-guide.md`](./knowledge/spoke-adoption-guide.md).

---

## 7. Manajemen State Sesi & Migrasi Antar-Chat (`02-session-state/`)

Untuk mencegah *context drift* pada proyek panjang atau saat berpindah sesi chat:
- **`active-session.json` & `schema.yaml`**: Menyimpan `primary_goal`, `locked_constraints`, `adopted_skills`, dan progres `subtasks`.
- **CLI Snapshot**: Gunakan `npm run session:status`, `npm run session:export`, dan `node 02-session-state/session-manager.js import --file ./session-snapshot.json`.
- **Panduan**: [`02-session-state/cross-project-handoff.md`](./02-session-state/cross-project-handoff.md) dan [`02-session-state/state-transitions.md`](./02-session-state/state-transitions.md).

---

## 8. Basis Pengetahuan Terverifikasi & Case-Bank (`04-case-bank/`)

Case-Bank menyimpan **35 Verified Cases** (pola produksi teruji + *anti-patterns* yang lulus **Dual-Approval** independen oleh `qa-engineer` dan `tech-critic`):
- **Keamanan & Infrastruktur**: HttpOnly cookie auth, larangan hardcoded secrets, Redis atomic lock Lua script, WebSocket jittered backoff, cross-device autonomous bootstrap, & relative path portability.
- **Database, Finansial & ERP**: Financial ledger pemisahan request vs disbursement insentif supir, PostgreSQL index optimization & enum type deduction, BOM HPP sync, cross-database settlement streaming FastExcel anti-OOM, production SQL dump sync, & UTF-8 BOM CSV Excel.
- **Frontend, E-Commerce & Operasional**: Single Unified Table DataTables, COD checkout & member order scoping anti-fraud, studio customizer & cache-buster, stacked profile UI, & pure client-side Web3 anti-hydration mismatch.
- **3D WebGL, Diagram & Video**: 3D Draco prosthesis configurator, millisecond Shorts retention timeline, `motlab`/`motlab-assets` code-as-video pipeline, `archify` interactive explainers, & `stack-diagram` cloud topology.

Lihat daftar lengkap seluruh 35 kasus via `npm run case:list` atau [`04-case-bank/index.json`](./04-case-bank/index.json), serta 46 studi kasus bug produksi di [`knowledge/bug-cases.md`](./knowledge/bug-cases.md).

---

## 9. Peta Rules (14), Workflows (10), Knowledge (16 + 7) & Stubs

1. **Enterprise Rules ([`rules/`](./rules/))**:
   - **Always-On Core (4)**: `00-core-guardrails.md`, `01-workflow-discipline.md`, `02-cognitive-mentor.md`, `03-commercial-value-lens.md`.
   - **Domain Engineering (10)**: `10-architecture.md`, `11-structure-routing.md`, `20-database.md`, `21-database-reasoning.md`, `30-ui-frontend.md`, `30-ui-component-reasoning.md`, `31-ui-reports.md`, `32-visual-first-engineering.md`, `40-security-rbac.md`, `50-report-export.md`.
2. **Standard Operating Workflows ([`workflows/`](./workflows/))**:
   - `task-review-protocol.md` (7 Pilar + `3A` Matriks Target + `3B` Core Flow/Edge-Case), `post-dev-qa.md`, `new-module.md`, `new-prd-feature.md`, `new-report.md`, `add-db-column.md`, `fix-403.md`, `multi-device-collaboration.md`, `playwright-testing.md`, `add-new-skill.md` (SOP tambah skill + Auto-Threshold Scaling Alarm).
3. **Knowledge Blueprints ([`knowledge/`](./knowledge/))**:
   - `catalog/01..07-*.md` (7 klaster modular 86 skill), `upstream-repos-registry.md`, `commercial-value-playbooks.md`, `personal-learning-vault-template.md`, `saas-agentic-office-blueprint.md`, `skill-modernization-tracker.md`, `hub-and-spoke-sync.md`, `spoke-adoption-guide.md`, `team-alignment-framework.md`, `stored-procedures-and-views.md`, `financial-ledger-transactions.md`, `web3-client-architecture.md`, `video-retention-engineering.md`, `production-db-sync.md`, `payment-logistics-integrations.md`, `bug-cases.md`, & `README.md`.
4. **Scaffolding Stubs & Navigasi Lokal**:
   - [`.agents/stubs/`](./.agents/stubs/) (`controller.stub`, `service.stub`, `repository.stub`) dan [`.agents/README.md`](./.agents/README.md).

---

## 10. Lisensi

Kerangka orkestrasi inti ini dilisensikan di bawah [MIT License](./LICENSE) &copy; 2026 Ahmad Arif. Untuk skill pihak ketiga yang bersumber dari repositori eksternal, setiap paket tetap mengikuti lisensi upstream masing-masing sebagaimana didokumentasikan secara transparan pada [`knowledge/upstream-repos-registry.md`](./knowledge/upstream-repos-registry.md).
