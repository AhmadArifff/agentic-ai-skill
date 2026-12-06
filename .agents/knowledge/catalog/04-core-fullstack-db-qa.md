# Katalog Klaster 04: Core Fullstack, Database, Security, QA & Browser (11 Skill)

Katalog lengkap 11 skill inti rekayasa perangkat lunak fullstack, arsitektur database modern, platform Supabase, audit keamanan defensif, pengujian otomatis, ekspor Excel cepat, dan delegasi browser terautentikasi.

---

## Matriks Keputusan Cepat (Fullstack & QA Routing)

| Tujuan Proyek | Pilih Skill Ini |
| :--- | :--- |
| **Perencanaan PRD, user stories, roadmap, sprint & arsitektur produk** | `pm` |
| **API backend, arsitektur 4-layer, auth, Redis lock, Docker/CI-CD** | `backend` |
| **Optimasi query GET, anti-N+1, index, Views/SP, & audit SQL multi-engine** | `database-architect` (`scripts/sql_audit.py`) |
| **Supabase Storage Buckets, RLS, Auth SSR, Edge Functions, Realtime & CLI** | `supabase` (`scripts/supabase_audit.py`) |
| **Engineering frontend Next.js / Vue 3 / Nuxt 3 / Vite / Pinia / WebSocket** | `frontend` |
| **Ekspor spreadsheet Excel besar cepat anti-OOM (`FastXlsxWriter`)** | `excel-export` |
| **Audit keamanan kode milik sendiri, trust-boundary, & redaksi secret/PII** | `defensive-security-review` (`scripts/redact_audit_log.py`) |
| **Strategi QA, race condition test, Vitest, & code quality review** | `qa` |
| **Pengujian E2E browser terisolasi (Playwright MCP / skrip otomatis)** | `playwright` (MCP) atau `playwright-skill` (skrip reusable) |
| **Aksi/ekstraksi JSON dari sesi Chrome/Edge nyata yang sudah login SSO/MFA** | `webbrain` |

---

## Daftar Lengkap 11 Skill

- `backend`: Rekayasa backend menyeluruh: desain API, skema DB, autentikasi/otorisasi (JWT, OAuth, Better Auth), guard clauses, result pattern, Redis atomic locking, konkurensi tinggi, Express/Laravel/Prisma/Supabase, WebSocket, Docker, & CI/CD.
- `database-architect`: Arsitektur database modern, akurasi data ACID, & optimasi `GET` relasional lintas engine (PostgreSQL 17/18 + Supabase, MySQL 8.4 LTS / MariaDB, SQLite WAL, & ORM Eloquent/Prisma/Drizzle/SQLAlchemy; distilasi netral `supabase/agent-skills` + `planetscale/database-skills` MIT + standar hub): anti-N+1 & anti-Cartesian, `LATERAL JOIN`, Keyset pagination, Covering/Partial/Functional Indexes, UUIDv7, Views, Materialized Views, Stored Procedures, Triggers, RLS initPlan, **Internet Research-First Protocol**, & auditor SQL lokal `scripts/sql_audit.py`.
- `defensive-security-review`: Metodologi audit keamanan kode defensif & manajemen kerentanan internal (pendamping role `security-engineer` & `rules/40-security-rbac.md`): penelusuran *trust boundary* berbasis hipotesis, 7-Point Defensive Triage Gate anti-false-positive, pola remediasi aman multi-stack, serta helper Python zero-dependency `scripts/redact_audit_log.py` untuk mendeteksi dan menyensor secret/PII pada laporan audit.
- `excel-export`: Pipeline ekspor laporan spreadsheet Excel (`.xlsx`) performa tinggi menggunakan `ReportExporter` dan `FastXlsxWriter` streaming vs PhpSpreadsheet (auto column sizing, number formatting, cursor chunking anti-OOM).
- `frontend`: Rekayasa frontend menyeluruh (Next.js, Vue 3, Nuxt 3, Vite, Pinia, Shadcn Vue, Vertical Slice, Repository/Adapter, WebSocket resilience) + UI/UX Pro Max Design Intelligence (50+ style, 97 palet warna, 57 pasangan font, 99 panduan UX, 25 tipe chart).
- `playwright`: Otomatisasi browser dan pengujian end-to-end (E2E) berbasis Playwright MCP: navigasi web, pengisian form, screenshot, inspeksi accessibility tree (AXTree), pemantauan console error, audit network request, & visual regression deterministik.
- `playwright-skill`: Otomatisasi browser lengkap dengan Playwright skrip mandiri: auto-deteksi dev server, penulisan skrip test reusable, cek responsif, validasi UX, login flow, dan link checks.
- `pm`: Manajemen produk end-to-end: pembuatan PRD, feature breakdown, user stories, rencana arsitektur, pemilihan metodologi Agile/Scrum/Kanban, roadmap, estimasi timeline, & penanganan sistem real-time/high-concurrency.
- `qa`: Strategi Quality Assurance menyeluruh: code review, deteksi bug, generasi test case, analisis performa, security review, deployment readiness, Vitest/Vue Test Utils/Playwright, race condition testing, & WebSocket resilience.
- `supabase`: Ekosistem platform & **Storage Buckets Supabase** (`supabase/agent-skills` MIT v0.1.2 + ekstensi hub): isolasi Private vs Public Bucket untuk dokumen & gambar, Signed URLs & Signed Upload URLs, kebijakan RLS `storage.objects` & folder scoping (`storage.foldername`), aturan upsert `INSERT+SELECT+UPDATE`, TUS resumable upload (>6 MB), protokol S3, on-the-fly Image Transformations, orphan cleanup, Auth/`@supabase/ssr` (`getClaims` Asymmetric JWT vs `getUser`), Edge Functions, Realtime, `pg_cron`/`pgmq`, IPv4 pooler `6543`, Keep-Alive CronJob, CLI/MCP, live `changelog.md`, & auditor lokal `scripts/supabase_audit.py`.
- `webbrain`: Delegasi tugas ke sesi browser Chrome/Edge nyata yang sudah login (cookies, SSO, MFA aktif) via ekstensi WebBrain & `@webbrain/mcp-server` (`webbrain_run`, `webbrain_extract` JSON Schema, HMAC pairing port `17374`, `/watch`, `/workflow`, `/teach`, Vision mode; melengkapi `playwright` yang khusus E2E test terisolasi).
