# AGENTS.md: Local Project Governance & Agentic Guidelines

> **Child Spoke Entry File**: File ini dibaca secara otomatis pada setiap sesi percakapan baru di lingkungan Antigravity, Claude Code, Codex, dan Cursor untuk proyek ini. Proyek ini mengadopsi tata kelola arsitektur dari **Master Hub** (`agentic AI`) dengan penyesuaian (*tailored customization*) untuk domain proyek ini.

---

## 1. Identitas Proyek & Single Source of Truth

- **Nama Proyek**: `{{PROJECT_NAME}}`
- **Domain & Tech Stack**: `{{TECH_STACK}}`
- **Spesifikasi Utama**: Lihat dokumen [PRD.md](../PRD.md) (atau `README.md`) di root proyek.
- **Session State Aktif**: Terkunci di [session-state.json](./session-state.json). Semua agen wajib membaca dan memperbarui status sub-tugas di file ini guna mencegah *context drift*.

---

## 2. Arsitektur multi-agen & Peran Utama

Sistem ini mewarisi siklus **OODA (Observe -> Orient -> Decide -> Act)** dan prinsip **No Self-Review** dari Master Hub:

### Peran Kunci yang Aktif di Proyek Ini:
1. **Generalist / Orchestration**:
   - `triage-router`: Gerbang utama penerima instruksi alami pengguna.
   - `goal-tracker`: Pengelola [session-state.json](./session-state.json) dan penjaga batasan terkunci (`established_constraints`).
2. **Builders (Pelaksana Teknis)**:
   - `{{PRIMARY_BUILDER_ROLE}}`: Pembangun logika domain, arsitektur, dan integrasi teknis.
   - `frontend-engineer`: Pembangun antarmuka pengguna, micro-interactions, dan visual responsif.
3. **Reviewers (Penguji Kualitas & Ketahanan)**:
   - `qa-engineer`: Boundary testing, validasi fungsional, dan automated test.
   - `tech-critic`: Devil's advocate independen, menantang asumsi, dan penjaga kualitas arsitektur.
   - `security-engineer`: Pengawal keamanan data, sanitasi input, dan proteksi kredensial.

---

## 2B. Skill Teradopsi & Skill Activation Gate (Anti Passive Skill Syndrome)

Proyek ini mengadopsi subset skill terarah dari **86 skill global** (`~/.gemini/config/skills/`) sesuai domain proyek agar agen tidak mengalami *Passive Skill Syndrome* (skill terpasang tapi tidak dibaca/dipakai):

{{ADOPTED_SKILLS_BLOCK}}

### Aturan Aktivasi Wajib di Setiap Siklus Kerja:
1. **Planning & Review**: Agen wajib mendeklarasikan skill aktif dari `adopted_skills` di [session-state.json](./session-state.json) yang relevan dengan tugas (bukan hanya untuk UI, melainkan juga Backend, 3D/WebGL, Video/Motion, ML, atau Browser Automation).
2. **Sebelum Coding (*Progressive Disclosure*)**: Agen **WAJIB membaca `SKILL.md`** dari setiap skill yang dideklarasikan sebelum menulis baris kode pertama, lalu mencatatnya pada `skill_activation_log`.
3. **Evaluasi & Optimize**: Jalankan checklist optimasi lintas-domain serta **Mandatory Delivery Gate 4-Blok** (`antislop`) sebelum serah terima ke reviewer/pengguna.

---

## 3. Kedaulatan Aturan Lokal (*Local Rules Precedence*)

1. **Aturan Domain Proyek Ini adalah Prioritas Utama**:
   Jika terdapat aturan spesifik di [PRD.md](../PRD.md), `RULES.md`, atau `rules/` lokal, sistem **100% mematuhi aturan lokal tersebut** untuk logika bisnis, skema data, dan alur aplikasi.
2. **Guardrails Global Tetap Aktif**:
   Standar keamanan (OWASP, larangan hardcoded secrets), filter anti-slop (bebas em dash, rasio kontras WCAG AA), protokol penjelasan 4-Pilar (`02-cognitive-mentor.md`), protokol lensa nilai jual & jalur uang (`03-commercial-value-lens.md`, bersifat additive tanpa menimpa aturan teknis lokal), dan 86 skill global (`skills/`) tetap aktif mengawal kualitas pengiriman (*Mandatory Delivery Gate*).
3. **Visual-First Engineering & Visual Anchor Protocol**: Dilarang keras melakukan *blind slicing*. Agen wajib menyajikan ASCII Wireframe di tahap review dan mengklarifikasi Jangkar Referensi (Metode A screenshot di `scratch/ui-references/`, Metode B kiblat desain Untitled UI/Stripe, atau Metode C AI mockup) sebelum menulis kode frontend ([`rules/32-visual-first-engineering.md`](./rules/32-visual-first-engineering.md)).
4. **Core Flow vs. Edge-Case Audit, Simulasi Data, Co-Developer Protection & Dynamic Timezone**: Pada setiap tahap Planning, Review, Evaluasi, dan Fix-Bug, wajib mendeklarasikan Data Engine Strategy (`Direct DB` vs `External API`), mengaudit celah *state-machine* lintas menu/layar, memisahkan temuan ke **`[CORE FLOW]`** vs **`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`** lengkap dengan **Tabel Simulasi Uji Dampak Berbasis Data Nyata (*read-only*)** dan **Matriks Target Perubahan**, menjaga timezone dinamis (`config('app.timezone')` / `APP_TIMEZONE`), menyimpan data ENUM/hari DB dalam Bahasa Inggris baku, serta mengaudit Git (`git blame`/`git diff`) agar tidak menimpa commit rekan developer tanpa izin.
5. **Batas Ukuran Berkas Kode (`<= 1.500` Baris), *Rule of 2*, *Grandfather + Boy Scout* & *Zero Logic Drift***: Target ideal `200-800` baris, evaluasi pemecahan sejak `> 1.000` baris, **Hard Cap `<= 1.500` baris** untuk setiap file kode sumber baru/refaktor (file legacy `> 1.500` baris tidak dibongkar mendadak, namun fitur baru wajib diekstrak ke sub-modul terpisah dengan 100% *Zero Logic Drift*). Jalankan `node .agents/scripts/check-file-size.mjs --changed` sebelum serah terima kode.
6. **Production Hardening (Zero Hardcoded Calc, Relative-Path HTTPS, Atomic Commit & Docs-First)**: Kalkulasi finansial/bisnis wajib 100% data real (blokir `422` bila master kosong, tanpa fallback angka tebakan); seluruh endpoint AJAX/fetch/URL JSON internal wajib relative path (`'/...'`, anti Mixed-Content HTTPS); pisah saran `git commit` secara atomic per fitur/menu bebas nama personal/meta-`.agents`; baca dulu dok modul, acuan modul saudara (*Sibling-Ref*), & *blast-radius* komponen bersama sebelum edit, serta jaga konsistensi token tema global & 5 cek Pre-Flight sebelum sesi Playwright.
6. **Post-Dev Visual Before-vs-After Recap, Scope/Parity Reality Check & Pre-Flight E2E Atlas**: Setiap selesai development/fix-bug wajib menyajikan Diagram Mermaid Before vs. After + Tabel Cakupan Data Nyata (tampil vs dikecualikan) + Tabel Cek Paritas Detail Referensi bila ada sistem acuan, serta menerapkan *Pre-Flight Atlas First*, *Zero-Bypass Hulu-ke-Hilir*, dan *Continuous Flow Enrichment* setiap sesi testing (SSOT: [`rules/01-workflow-discipline.md`](./rules/01-workflow-discipline.md) Bag. `8` & `9`).

---

## 4. Struktur Direktori Tata Kelola Lokal (`.agents/`)

- [session-state.json](./session-state.json): Single Source of Truth memori sesi aktif, sasaran utama, dan status sub-tugas saat ini (tidak bergantung pada PRD.md).
- `rules/`:
  - [00-core-guardrails.md](./rules/00-core-guardrails.md): Aturan mutlak keamanan dan kepatuhan sistem.
  - [01-workflow-discipline.md](./rules/01-workflow-discipline.md): Disiplin OODA loop, 7 pilar task review, pelacakan sesi, dan eliminasi zombie code.
  - [02-cognitive-mentor.md](./rules/02-cognitive-mentor.md): Protokol pendamping kognitif personal (penalaran 4-Pilar, Inti Ingatan anti-lupa, Global Learning Vault `~/.gemini/config/learning-vault.md`, Internet-First, & paritas jujur Antigravity vs Claude tanpa menimpa aturan teknis lokal).
  - [03-commercial-value-lens.md](./rules/03-commercial-value-lens.md): Protokol lensa nilai jual & jalur uang (*Commercial Core Value* / *Money Path*) lintas 5 arketipe proyek (Clip Content Reward CPM, SaaS, E-Commerce/POS, Revenue Protection B2B, & Agency ROI) secara additive tanpa menimpa aturan teknis lokal.
  - [10-domain-architecture.md](./rules/10-domain-architecture.md): Standar arsitektur teknis spesifik proyek (kepatuhan standar eksisting atau perumusan OOP/Repository modular).
  - [20-database-storage.md](./rules/20-database-storage.md): Standar integrasi basis data, injeksi data, manajemen bucket storage aset, serta optimasi Stored Procedures & Database Views.
  - [30-ui-component-reasoning.md](./rules/30-ui-component-reasoning.md): Matriks reasoning elemen UI (Toast vs Modal vs Drawer vs Popover vs Inline Alert).
  - [32-visual-first-engineering.md](./rules/32-visual-first-engineering.md): Protokol Visual Planning Gate (ASCII wireframe), Visual Anchor (scratch/ui-references/), dan 4 Invarian Visual Craftsmanship.
- `workflows/`:
  - [git-workflow.md](./workflows/git-workflow.md): Protokol Git Pull-Before-Build & Pull-Before-Push untuk mencegah merge conflict.
  - [task-review-protocol.md](./workflows/task-review-protocol.md): Evaluasi 7 pilar sebelum penulisan kode baru.
  - [new-feature-lifecycle.md](./workflows/new-feature-lifecycle.md): Siklus hidup pengembangan fitur dari awal hingga lolos QA.
  - [record-bug-case.md](./workflows/record-bug-case.md): SOP wajib pencatatan setiap bug/ketidaksesuaian ke bank kasus lokal.
- `knowledge/cases/`: Catatan preseden bug produksi lokal yang telah terselesaikan agar agen tidak mengulangi kesalahan yang sama.

