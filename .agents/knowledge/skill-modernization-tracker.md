# Skill Modernization & Internet-Adaptive Freshness Tracker

Dokumen ini merupakan **backlog resmi lintas gelombang** untuk memodernisasi skill di Master Hub (`agentic AI`) agar setiap domain:
1. Menggunakan praktik terbaik terkini sesuai rilis resmi terbaru (tidak tertinggal pada pola lama).
2. Memiliki **Internet Research-First Protocol** (verifikasi versi stack & dokumentasi resmi via `search_web` sebelum menyarankan fitur yang sensitif terhadap versi).
3. Dilengkapi alat audit/verifikasi lokal zero-dependency bila memungkinkan, tanpa bloat repositori.

---

## Kontrak Standar "Internet-Adaptive Skill" (Berlaku untuk Semua Gelombang)

Setiap skill yang dimodernisasi wajib memenuhi 4 kriteria berikut sebelum naik status menjadi `done`:
1. **Stack & Version Detection First**: Agen wajib memeriksa versi tool/framework/engine nyata di repositori proyek (`package.json`, `composer.json`, `pyproject.toml`, `schema.prisma`, dump SQL, dll.) sebelum memberi rekomendasi.
2. **Official-Docs Web Verification**: Untuk fitur yang berubah antar versi mayor atau engine/library yang belum tercatat di referensi lokal, agen wajib menjalankan `search_web` ke dokumentasi resmi dan menyebutkan versi target secara eksplisit.
3. **Zero Vendor Shill & Anti-Slop Compliance**: Menyaring bias promosi vendor dari skill pihak ketiga, mematuhi aturan Zero Em Dash (R-02), dan menjaga Zero-Overlap Routing terhadap skill hub lainnya.
4. **Honest Offline Fallback**: Jika akses internet tidak tersedia saat eksekusi, agen wajib menyatakan secara jujur bagian mana yang belum diverifikasi terhadap dokumentasi rilis terbaru.

---

## Peta Gelombang Modernisasi (*Modernization Waves*)

| Wave | Domain & Target Skill | Fokus Modernisasi & Internet Research-First | Status | Tanggal / Catatan |
| :---: | :--- | :--- | :---: | :--- |
| **Wave 1** | **Database, Relational Optimization & Supabase Platform/Storage**: `database-architect` (#81, baru), `supabase` (#82, baru), sinkronisasi pointer di `backend` & `backend-engineer` | Optimasi `GET` antar relasi (anti-N+1, anti-Cartesian, `LATERAL JOIN`, Keyset pagination, Prisma `relationJoins`, Drizzle, Eloquent), fitur native lintas engine (PostgreSQL 17/18 + Supabase, MySQL 8.4 LTS / MariaDB, SQLite WAL, Views, Materialized Views, Stored Procedures, Triggers, Covering/Partial/Functional Indexes, UUIDv7), **Supabase Storage Buckets** (Private/Public dokumen & gambar, `storage.objects` RLS + aturan upsert `INSERT+SELECT+UPDATE`, Signed URLs, TUS resumable >6 MB, S3 protocol, Image Transformations, orphan cleanup), **Supabase Auth/`@supabase/ssr` (`getClaims`/`getUser`)**, Edge Functions, Realtime, `pg_cron`/`pgmq`, IPv4 pooler `6543`, protokol `search_web`/`changelog.md` wajib, & auditor lokal `sql_audit.py` + `supabase_audit.py`. | **DONE** | `2026-12-04` (Distilasi `supabase/agent-skills` MIT v0.1.2 + `planetscale/database-skills` MIT + SQLite/ORM + Storage/Auth 2025/2026 + hub production rules) |
| **Wave 2** | **Backend API, Auth & Security**: `backend`, `defensive-security-review`, `excel-export` | Cek rilis terbaru Express 5 / Fastify / Laravel 11-12, Better Auth / OAuth 2.1 / Passkeys, Redis 8 locking/streams, OWASP Top 10 / API Security terkini, serta integrasi pointer ketat ke `database-architect`. | **QUEUED** | Menunggu instruksi user di sesi berikutnya |
| **Wave 3** | **Frontend, UI Systems & Design**: `frontend`, `shadcn-ui`, `untitled-ui`, `21st-dev`, `magic-ui`, `motion`, `unslop`, `antislop*` | Verifikasi rilis terbaru Next.js 16 / React 19 / Nuxt 4 / Vue 3.5+ / Tailwind CSS v4 (CSS-first `@theme`) / Motion v12+, serta cek pola aksesibilitas WCAG 2.2 AA terbaru. | **QUEUED** | Menunggu Wave 2 selesai |
| **Wave 4** | **QA, Testing & Browser Automation**: `qa`, `playwright`, `playwright-skill`, `webbrain`, `clipy` | Verifikasi fitur terbaru Playwright (aria snapshots, clock API, trace viewer), Vitest, dan pola anti-flaky E2E / visual regression terkini. | **QUEUED** | Menunggu Wave 3 selesai |
| **Wave 5** | **AI, Video, Audio & 3D Toolchains**: `brief2mp4`, `remocn`, `ffmpeg-skill`, `make-an-anime`, `rea-video`, `voxcpm`, `audio8-tts`, `comfyui`, `threejs-*`, `diorama`, `teardown` | Verifikasi perubahan cepat pada rilis model AI/TTS/video (VoxCPM, Audio8, Remotion 4.x, HyperFrames, ComfyUI, Three.js WebGPU renderer) agar perintah CLI, flag, dan lisensi tidak kadaluarsa. | **QUEUED** | Menunggu Wave 4 selesai |

---

## Aturan Pengelolaan Tracker

1. **Bertahap Satu Gelombang per Sesi**: Kerjakan 1 gelombang penuh hingga lolos `npm run test:system` dan smoke test lokal sebelum membuka gelombang berikutnya agar kualitas terjaga dan tidak terjadi *scope creep*.
2. **Sinkron dengan `02-session-state/active-session.json`**: Setiap gelombang yang dimulai (`in_progress`) atau selesai (`done`) wajib dicatat pada `subtasks` di `02-session-state/active-session.json` agar `goal-tracker` selalu akurat lintas percakapan.
3. **Jejak Evaluasi**: Jika pada suatu gelombang ditemukan repo skill open-source baru yang lebih kuat dan berlisensi permisif (MIT / Apache-2.0), lakukan inspeksi keamanan + Zero-Overlap Audit sesuai `workflows/add-new-skill.md` sebelum adopsi.
