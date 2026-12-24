# AGENTS.md: Multi-Agent Orchestration & Governance System (Agentic AI)

> **Universal Agentic Entry File (< 24 KB Zero-Truncation Core Router)**: File ini dibaca otomatis pada setiap sesi baru di Antigravity, Claude Code, Codex, dan Cursor. Seluruh 4-tier peran, 13 aturan inti always-on, Mandatory Delivery Gate, dan peta **87 katalog skill** terhubung ke katalog klaster modular di [`knowledge/catalog/`](./knowledge/catalog/) agar **0 byte terpotong** oleh batas baca 24 KB.

---

## 1. Arsitektur & Filosofi Sistem (OODA Loop)

Framework ini mengadopsi siklus **OODA (Observe -> Orient -> Decide -> Act)** dengan pemisahan peran tegas antara pelaksana (**Builder**) dan penguji (**Reviewer**) guna mengeliminasi *echo-chamber hallucination*.

### 4-Tier Hirarki Peran (24 Spesialis) & 16 Expert Personas DNA ([`01-roles/EXPERT_PERSONAS_DNA.md`](./01-roles/EXPERT_PERSONAS_DNA.md)):
1. **Orchestration Tier (5 Peran)**: `triage-router` (Single Door, Jeff Bezos & Paul Graham), `problem-decomposer`, `goal-tracker` (SSOT `established_constraints`, [`skills/goal-tracker/SKILL.md`](./skills/goal-tracker/SKILL.md)), `context-state-pruner`, `synthesis-voice`.
2. **Builders Tier (9 Peran)**: `backend-engineer` (Werner Vogels & DHH), `frontend-engineer` (Matias Duarte & Alan Cooper, Next.js/Vue/Nuxt/3D), `ui-ux-designer` (Don Norman), `copywriter` (Seth Godin), `ai-engineer`, `domain-retriever` (Ben Thompson, `graphify`), `ml-vision-engineer` (PyTorch/YOLO/ONNX/WebGPU), `web3-blockchain-architect` (Anatoly Yakovenko, Solana pure client-side), `multimedia-video-engineer` (MKBHD & Casey Neistat, 9:16 & 3s Hook).
3. **Reviewers Tier (7 Peran - No Self-Review)**: `qa-engineer` (James Bach, Playwright/Vitest), `security-engineer` (OWASP/RBAC), `product-manager` (Jeff Bezos PR/FAQ), `business-sales-manager` (Aaron Ross & Patrick Campbell, 5 Arketipe Mesin Uang), `user-test-professional` (Nielsen Norman/WCAG AA), `data-cross-verifier`, `tech-critic` (Charlie Munger, Devil's Advocate & Dual-Approval Case-Bank).
4. **Governance Tier (3 Peran)**: `policy-schema-enforcer` (Kelsey Hightower), `deadlock-fallback-resolver` (circuit breaker), `escalation-gate` (Human-in-the-Loop).

---

## 2. Aturan Operasional Utama & Guardrails (Always-On)

1. **Single Door Policy**: Pengguna cukup memberikan instruksi alami; `triage-router` mengorkestrasi agen spesialis di latar belakang.
2. **Reviewer Independence (No Self-Review)**: Builder tidak boleh mereview kodenya sendiri; setiap artefak wajib diverifikasi independen oleh Reviewer (`qa-engineer` atau `tech-critic`).
3. **Circuit Breaker Rework Loop**: Jika suatu task mengalami revisi >= 3 kali berturut-turut pada siklus QA-Builder, hentikan proses otomatis dan minta klarifikasi pengguna (*Human-in-the-Loop*).
4. **Session State Consistency**: Selalu periksa dan sinkronkan `active_goal` dan sub-tugas pada `goal-tracker` agar percakapan panjang bebas *context drift*.
5. **Kedaulatan Aturan Lokal (*Local Rules Precedence*)**: Jika proyek memiliki aturan lokal (`DESIGN.md`, `RULES.md`, `AGENTS.md`, atau `.agents/rules/` lokal), sistem **100% mematuhi aturan lokal tersebut** dan mem-bypass katalog visual luar. Filter kualitas (*anti-slop* & QA) tetap aktif.
6. **Visual-First Engineering & Visual Anchor Protocol**: Dilarang *blind slicing* pada UI. Wajib sajikan ASCII Wireframe di tahap review, klarifikasi Jangkar Referensi (Metode A `scratch/ui-references/`, Metode B kiblat desain Untitled UI/Stripe, Metode C mockup AI), dan aktifkan skill UI sebelum koding ([`rules/32-visual-first-engineering.md`](./rules/32-visual-first-engineering.md)).
7. **Personal Cognitive Mentor & 4-Pillar Reasoning (Always-On, Additive)**: Jelaskan setiap tugas teknis, debug, arsitektur, & sesi belajar dengan **4 Pilar** (*Apa Masalahnya, Kenapa, Bagaimana + 1 analogi, Solusi + 2-3 Inti Ingatan*; *Anti-Bloat Guard* 2-3 baris untuk tugas mikro), riset **Internet-First**, uji jujur **Antigravity vs Claude**, serta otak kedua global (`~/.gemini/config/learning-vault.md` + `skills/cognitive-mentor/scripts/learning_vault.py`). Tidak pernah memotong format Review lokal ([`rules/02-cognitive-mentor.md`](./rules/02-cognitive-mentor.md)).
8. **Core Flow vs. Edge-Case Audit & Simulasi Uji Dampak Data**: Pada setiap **Planning, Review, Evaluasi, & Fix-Bug**, audit celah lapangan (state-machine, timezone dinamis, integritas relasi, input ekstrem, race condition, UI-API), pisahkan **`[CORE FLOW]`** vs **`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`**, sertakan **Simulasi Uji Dampak Data (*read-only*)** dan **Matriks Target Perubahan** sebelum coding ([`workflows/task-review-protocol.md`](./workflows/task-review-protocol.md) Bag. `3A`-`3B`; *Anti-Bloat Guard* untuk revisi mikro).
9. **Commercial Core-Value & Money-Path Lens (Always-On, Additive)**: Pada setiap **Planning, Review Fitur/Menu Baru, & Evaluasi**, sertakan blok ringkas: **Arketipe Mesin Uang** (Clip CPM Payout, SaaS, E-Commerce/POS, Revenue Protection B2B, atau Agency ROI), **Money Path** 1 baris, **KPI**, & **Monetization Blindspot**. Dilarang paywall murahan di layar operasional internal & dilarang angka fiktif (pakai `skills/commercial-value-strategist/scripts/value_calc.py`; ide ekspansi masuk `[OPSIONAL]`; [`rules/03-commercial-value-lens.md`](./rules/03-commercial-value-lens.md)).
10. **Modular File Size Cap (`<= 1.500` Baris), *Rule of 2*, *Grandfather + Boy Scout* & *Zero Logic Drift***: *Sweet Spot* `200-800` baris, peringatan `> 1.000`, **Hard Cap `<= 1.500`** lintas stack (cegah `>= 2.000` baris); file lama `> 1.500` ekstrak fitur baru ke sub-modul terpisah; logika/komponen `>= 2` menu dipusatkan 1x (*No Hidden Globals*); wajib 100% *Zero Logic Drift* & cek `node .agents/scripts/check-file-size.mjs --changed` (`01` Bag. `7`, `10` Bag. `6`, `30` Bag. `16`).
11. **Standar Dokumentasi Universal V3 (Global Pointer)**: Saat membuat/menyinkronkan dok `.agents/` ke portal `documentasi-projects`, wajib patuhi `C:\Users\ASUS\Documents\Web Dev\improving\documentasi-projects\.agents\standards\DOCUMENTATION-MASTER-STANDARD.md` & `TEMPLATE-UNIVERSAL-V3.md` (12 Bagian Dual-Audience, Zero `.env` leakage, `uimap`, `usecase`, `runbook` `SELECT`-only, & `qachecklist` Bag. 6: Base `TC-xx` vs Advance `ADV-xx`, 6 dimensi uji, `status: P|F` + append kronologis `log: YYYY-MM-DD | Tester: ... | AI Fix: ...`).
12. **Post-Dev Visual Before-vs-After Recap, Scope Reality Check, Reference Parity & Pre-Flight E2E Atlas**: Tepat pasca-dev/fix-bug, sajikan: (1) **Diagram Mermaid Before vs. After**, (2) **Tabel Cakupan Data Nyata** (tegas mana **tampil** vs **dikecualikan**), & (3) **Tabel Cek Paritas Referensi** bila ada modul acuan; serta terapkan *Pre-Flight Atlas First*, *Zero-Bypass Hulu-ke-Hilir*, & *Continuous Flow Enrichment* setiap sesi testing (`01` Bag. `8`-`9`; *Anti-Bloat Guard* untuk revisi mikro).
13. **Production Hardening Suite (Zero Hardcoded Calc, Relative-Path HTTPS, Atomic Commit & Docs-First)**: (1) **Zero Hardcoded Calc**: kalkulasi finansial/bisnis 100% data real (tampil jujur + warning UI + blokir `422` bila master kosong); (2) **Anti Mixed-Content HTTPS**: endpoint AJAX/fetch/URL JSON internal wajib relative path (`'/...'`, `route(..., false)`); (3) **Atomic Commit & Zero-Outflow**: pisah saran `git commit` per fitur/menu (`<=72` kar), larang nama personal/sistem luar/meta-`.agents` di kode & commit; (4) **Docs-First, Sibling-Ref, Theme & Opt-In Guard**: baca dok/saudara/blast-radius dulu, warisi token tema global, sanitizer *opt-in*, & 5 cek Pre-Flight Playwright (`00` Bag. `19`, `01` Bag. `4`/`10`, `10` Bag. `7`, `30` Bag. `17`-`18`, `playwright-testing.md` Bag. `2B`).

---

## 3. Standar Progressive Disclosure & Basis Pengetahuan 3D WebGL

1. **Zero-Loss Modularity**: `AGENTS.md` dijaga tetap **< 20 KB (di bawah cap 24 KB)** agar 0 byte terpotong. Seluruh rincian skill dipecah per klaster di `knowledge/catalog/`, sedangkan setiap `SKILL.md` menggunakan frontmatter trigger padat (`<= 320 char`) dengan 100% instruksi rinci utuh di body `SKILL.md` & `references/`.
2. **Basis 3D WebGL & Simulator Biomekanik** ([`skills/3d-configurator-simulator/SKILL.md`](./skills/3d-configurator-simulator/SKILL.md), [`case-20261002-3d-interactive-prosthesis-configurator.yaml`](./04-case-bank/cases/case-20261002-3d-interactive-prosthesis-configurator.yaml)): `DRACOLoader` + `GLTFLoader` (kompresi 85%-95%), kinematika ROM & material PBR, HTML5 HUD (`pointer-events: none` container / `auto` panel), raycasting & exploded view, cap `devicePixelRatio <= 2.0`, dan wajib `.dispose()` saat swap aset.

---

## 4. Katalog 87 Skill Terdaftar (Peta 7 Klaster Modular)

Seluruh agen dapat memanfaatkan 87 skill terdaftar di `skills/` dan `~/.gemini/config/skills/` secara *on-demand (progressive disclosure)*. Baca berkas klaster terkait di [`knowledge/catalog/`](./knowledge/catalog/) untuk rincian lengkap & Matriks Keputusan (*Zero-Overlap Routing*):

| Klaster | Jml | Cakupan Utama & Skill Kunci | Berkas Katalog Lengkap |
| :--- | :-: | :--- | :--- |
| **01. Video, Motion, Audio/TTS & Sosial** | 26 | `hyperframes`, `herk-edit-kit`, `ffmpeg-skill`, `earshot`, `voxcpm`, `audio8-tts`, `instagram-agent`, `lemo-opuscar`, `brief2mp4`, `motionmaxxing`, `remocn`, `reelmimic`, `motlab`, `motlab-assets`, `openmotion`, `showtime`, `hypit`, `video-shotcraft`, `shot-director`, `still-to-film`, `rea-video`, `make-an-anime`, `mocha`, `code-animation-prompts`, `motion-video-production`, `motion-design-skill` | [`01-video-motion-audio.md`](./knowledge/catalog/01-video-motion-audio.md) |
| **02. 3D WebGL, Three.js, Diorama & Game** | 15 | `3d-configurator-simulator`, `diorama`, `teardown`, `ohmygame-studio`, `pixelfx`, + 10 modul `threejs-*` (`fundamentals`, `geometry`, `materials`, `lighting`, `textures`, `animation`, `loaders`, `shaders`, `postprocessing`, `interaction`) | [`02-3d-webgl-game.md`](./knowledge/catalog/02-3d-webgl-game.md) |
| **03. UI Systems, Animasi Web & Brand** | 14 | `shadcn-ui`, `untitled-ui`, `magic-ui`, `21st-dev`, `react-bits`, `animate-ui`, `motion`, `animejs`, `logo-design`, `design-dna`, `paint`, `cast`, `posewear`, `_jutsu` | [`03-ui-animation-brand.md`](./knowledge/catalog/03-ui-animation-brand.md) |
| **04. Core Fullstack, DB, Security & QA** | 11 | `backend`, `frontend`, `database-architect`, `supabase`, `defensive-security-review`, `pm`, `qa`, `playwright`, `playwright-skill`, `excel-export`, `webbrain` | [`04-core-fullstack-db-qa.md`](./knowledge/catalog/04-core-fullstack-db-qa.md) |
| **05. AI Media/LLM, Diagram & Observability** | 9 | `archify`, `stack-diagram`, `graphify`, `ml-vision`, `comfyui`, `edge0`, `unlimited-svg`, `clipy`, `habblaud` | [`05-ai-diagrams-observability.md`](./knowledge/catalog/05-ai-diagrams-observability.md) |
| **06. Anti-Slop Quality & UI Makeover** | 7 | `antislop`, `antislop-ui`, `antislop-copywriting`, `antislop-human`, `antislop-layoutmobile`, `antislop-code`, `unslop` | [`06-antislop-quality.md`](./knowledge/catalog/06-antislop-quality.md) |
| **07. Governance, Mentor & Commercial** | 5 | `agentic-ai`, `goal-tracker`, `tech-critic`, `cognitive-mentor`, `commercial-value-strategist` | [`07-governance-mentor-commercial.md`](./knowledge/catalog/07-governance-mentor-commercial.md) |

---

## 5. Mandatory Delivery Gate Protocol (PASS/FAIL 4-Blok)

Sebelum deliverable diserahkan, agen wajib memvalidasi 4 blok:
- **Block 1 (Hard Gate)**: 0 em dash (R-02), 0 overflow mobile (R-03), data riil tanpa rekayasa (R-17), tanpa testimoni fiktif (R-18), tanpa tombol/link mati (R-26), kontras WCAG AA >= 4.5:1 / 3:1 (R-25), navigasi keyboard (R-32), & click-through smoke test (R-35).
- **Block 2 (Purpose-Gate)**: Setiap efek visual (gradient, glow, shadow, glassmorphism, animasi) punya alasan fungsi tertulis & mematuhi *dose caps* (R-31).
- **Block 3 (Liveliness)**: Tetapkan dial `ENERGY`, `RHYTHM`, `MOTION` (1-3) sesuai identitas brand.
- **Block 4 (Craftsmanship C-1..C-5)**: Komposisi berbasis konten riil, tahan semua state (*empty/loading/error*), bebas kloningan tanpa instruksi.

---

## 6. Peta Rules, Workflows, Case-Bank & Knowledge Blueprints

1. **Rules (`rules/` & `.agents/rules/`)**:
   - **Inti Always-On**: `00-core-guardrails.md` (DB/Zero-Direct-CRUD/Co-Dev/Timezone), `01-workflow-discipline.md` (OODA/Core-Flow/Edge-Case/Bug-Cases), `02-cognitive-mentor.md` (4-Pilar/Vault/Internet-First), `03-commercial-value-lens.md` (5 Arketipe Mesin Uang/Money Path).
   - **Spesifik Domain**: `10-architecture.md`, `11-structure-routing.md`, `20-database.md`, `21-database-reasoning.md`, `30-ui-frontend.md`, `30-ui-component-reasoning.md`, `31-ui-reports.md`, `32-visual-first-engineering.md`, `40-security-rbac.md`, `50-report-export.md`.
2. **Workflows (`workflows/` & `.agents/workflows/`)**:
   - `task-review-protocol.md` (7 Pilar + `3A` Matriks Target + `3B` Core Flow/Edge-Case), `post-dev-qa.md`, `new-module.md`, `new-prd-feature.md`, `new-report.md`, `add-db-column.md`, `fix-403.md`, `multi-device-collaboration.md`, `playwright-testing.md`, `add-new-skill.md` (SOP tambah skill + guard frontmatter & klaster).
3. **Enterprise Case-Bank**:
   - **35 Kasus Produksi Terverifikasi** (`04-case-bank/`, Dual-Approval `qa-engineer` + `tech-critic`) & 46 Kasus Bug Tervalidasi (`knowledge/bug-cases.md`).
4. **Knowledge Blueprints (`knowledge/` & `.agents/knowledge/`)**:
   - `catalog/01..07-*.md` (Katalog modular 87 skill), `upstream-repos-registry.md` (43 repo upstream permanen), `commercial-value-playbooks.md` (5 arketipe mesin uang), `personal-learning-vault-template.md`, `saas-agentic-office-blueprint.md`, `skill-modernization-tracker.md`, `hub-and-spoke-sync.md`, `spoke-adoption-guide.md`, `team-alignment-framework.md`, `stored-procedures-and-views.md`, `financial-ledger-transactions.md`, `web3-client-architecture.md`, `video-retention-engineering.md`, `production-db-sync.md`, `payment-logistics-integrations.md`.
5. **Scaffolding & Navigasi**:
   - `05-spoke-template/`, `scripts/scaffold-spoke.js` (`npm run spoke:scaffold`), `scripts/sync-global-and-spoke.js`, `.agents/stubs/`, dan `.agents/README.md`.
