# Peta Tata Kelola & Aturan Kerja (Antigravity & Agentic AI Rules Map)

Selamat datang di direktori tata kelola aturan dan pengetahuan proyek **Agentic AI**. Seluruh aturan kode, alur kerja, dan keahlian telah dipecah secara modular untuk efisiensi token budget, kepatuhan arsitektur, dan ketahanan sistem multi-agen.

> [!NOTE]
> File auto-load utama yang terbaca otomatis di setiap sesi percakapan baru adalah [`AGENTS.md`](../AGENTS.md) di root workspace. File tersebut mendefinisikan hirarki 4-tier peran, siklus OODA, dan pointer ke direktori ini.

---

## 1. Aturan Mutlak (Selalu Aktif)
Setiap sesi pengerjaan AI Agent **WAJIB** tunduk pada dua dokumen inti ini:
* **[00-core-guardrails.md](./rules/00-core-guardrails.md)**: Larangan keras (larangan bypass Controller/Service/Repository, bypass RBAC, hardcode kredensial rahasia, dan larangan otomasi browser tanpa izin eksplisit).
* **[01-workflow-discipline.md](./rules/01-workflow-discipline.md)**: Siklus OODA, Human-in-the-Loop review gate, task boundary (anti scope-creep), pembersihan berkas scratch/zombie code, higienitas komentar kode (anti-slop), dan label UI bebas jargon teknis.

---

## 2. Peta Aturan Berdasarkan Area Kerja (*Task-Based Rules*)

Gunakan panduan berikut untuk membuka dan mematuhi dokumen spesifik sesuai konteks file yang sedang dikerjakan:

| Jika Sedang Mengerjakan... | Buka & Patuhi Dokumen: | Cakupan Utama |
| :--- | :--- | :--- |
| **Backend & Business Logic** (`app/**`, `src/backend/**`) | **[10-architecture.md](./rules/10-architecture.md)** | Pemisahan 4-layer: Controller -> Service -> Repository -> Model. Transaction safety & guard clauses. |
| **Routing & Modul** (`routes/**`, `api/**`) | **[11-structure-routing.md](./rules/11-structure-routing.md)** | Standar import `use` di header, isolasi grup rute controller, dan modular `routes/partials/`. |
| **Database & Skema Data** (`database/**`, `migrations/**`) | **[20-database.md](./rules/20-database.md)** | Kepatuhan skema ground-truth, migrasi statis `Schema::create`, SQL manual permission, SP & View. |
| **Database Reasoning (Legacy vs Modern)** | **[21-database-reasoning.md](./rules/21-database-reasoning.md)** | Pemetaan evolusi skema basis data Legacy Monolitik vs Modern Normalized. |
| **UI Form, Modal & Responsivitas** (`resources/views/**`, `components/**`) | **[30-ui-frontend.md](./rules/30-ui-frontend.md)** | Anti-clipping modal datepicker, Single Title header index tanpa breadcrumb, breadcrumb form, mobile friendly. |
| **UI Component Reasoning & Z-Index** | **[30-ui-component-reasoning.md](./rules/30-ui-component-reasoning.md)** | Matriks reasoning elemen UI (Toast vs Modal vs Drawer vs Popover vs Inline Alert) dan skala Z-index. |
| **Tabel Laporan & Data Finansial** (`reports/*`, `settlements/*`) | **[31-ui-reports.md](./rules/31-ui-reports.md)** | Single Unified Table, Zero-Double-Scroll DataTables, Pure Numeric Typography (tanpa "Rp "), pewarnaan semantik. |
| **Visual-First Engineering & Mockups** | **[32-visual-first-engineering.md](./rules/32-visual-first-engineering.md)** | Protokol Visual Planning Gate (ASCII wireframe), Visual Anchor (`scratch/ui-references/`), dan 4 Invarian Visual. |
| **Keamanan & Otorisasi RBAC** | **[40-security-rbac.md](./rules/40-security-rbac.md)** | Validasi hak akses controller, sanitasi input XSS/SQLi, proteksi IDOR, dan kredensial acak unik. |
| **Fitur Ekspor Spreadsheet Excel** | **[50-report-export.md](./rules/50-report-export.md)** | Ekspor berkecepatan tinggi dengan FastXlsxWriter/FastExcel streaming anti-OOM (Out-Of-Memory). |

---

## 3. Direktori Prosedur Kerja Baku (*Workflows*)
Saat menjalankan skenario pekerjaan tertentu, ikuti alur langkah-demi-langkah berikut:
* **[workflows/task-review-protocol.md](./workflows/task-review-protocol.md)**: **[WAJIB]** Protokol Review Task Sebelum Development (Evaluasi 7 Pilar & Persetujuan Pengguna).
* **[workflows/post-dev-qa.md](./workflows/post-dev-qa.md)**: SOP Post-Development QA on-demand (Tier 1 Fast Kernel & Rollback-Safe QA via `qa-kernel.php` & Tier 2 Playwright Browser Flow).
* **[workflows/new-module.md](./workflows/new-module.md)**: Langkah pembuatan modul CRUD / domain baru end-to-end.
* **[workflows/new-prd-feature.md](./workflows/new-prd-feature.md)**: Siklus hidup pembuatan fitur berbasis PRD (PRD -> DB -> Types -> API -> UI -> QA -> Gate).
* **[workflows/new-report.md](./workflows/new-report.md)**: Langkah pembuatan modul Laporan Tabular dan Finansial.
* **[workflows/add-db-column.md](./workflows/add-db-column.md)**: Prosedur penambahan kolom database produksi aman tanpa downtime.
* **[workflows/fix-403.md](./workflows/fix-403.md)**: Panduan diagnosis cepat dan resolusi izin/otorisasi 403 Forbidden.
* **[workflows/multi-device-collaboration.md](./workflows/multi-device-collaboration.md)**: Protokol kolaborasi multi-perangkat (`git pull --rebase origin main`, linear history, zero conflict).
* **[workflows/playwright-testing.md](./workflows/playwright-testing.md)**: SOP Pengujian Browser Playwright otomatis (Hanya jika diminta eksplisit oleh pengguna).
* **[workflows/add-new-skill.md](./workflows/add-new-skill.md)**: SOP baku penambahan skill baru (inspeksi aman, audit Zero-Overlap/Hybrid, pemetaan `adoptedSkills` scaffolder, sinkronisasi 3-arah, dan validasi otomatis).

---

## 4. Bank Kasus Bug & Solusi (*Knowledge Base*)
Setiap temuan bug produksi, akar masalah, dan perbaikan teruji dicatat secara permanen:
* **[knowledge/README.md](./knowledge/README.md)**: Tata kelola dan format pencatatan kasus bug.
* **[knowledge/bug-cases.md](./knowledge/bug-cases.md)**: Daftar riwayat kasus bug tervalidasi (`Kasus #01` s.d `Kasus #47`).
* **[knowledge/team-alignment-framework.md](./knowledge/team-alignment-framework.md)**: Pola briefing 3 Kalimat Emas ke stakeholder, Contract-First JSON protocol, & Kamus Zero-Jargon.
* **[knowledge/hub-and-spoke-sync.md](./knowledge/hub-and-spoke-sync.md)**: Protokol Master Hub (`agentic AI`) vs Child Spokes (`E-Comerce-BucketFlowers`, `adminShuttleV3`, dll).
* **[knowledge/spoke-adoption-guide.md](./knowledge/spoke-adoption-guide.md)**: Panduan adopsi starter pack, 2 pertanyaan kustomisasi onboarding (Git & DB).
* **[knowledge/stored-procedures-and-views.md](./knowledge/stored-procedures-and-views.md)**: Blueprint Stored Procedures & Database Views untuk MySQL (`adminShuttleV3`) & Supabase/Postgres.
* **[knowledge/financial-ledger-transactions.md](./knowledge/financial-ledger-transactions.md)**: Blueprint pemisahan tabel request vs disbursement penarikan insentif supir dengan atomic lock.
* **[knowledge/production-db-sync.md](./knowledge/production-db-sync.md)**: SOP sanitasi dan mitigasi schema drift impor dump SQL produksi.
* **[knowledge/payment-logistics-integrations.md](./knowledge/payment-logistics-integrations.md)**: Blueprint integrasi payment gateway Midtrans/QRIS dan agregator logistik Biteship.
* **[knowledge/video-retention-engineering.md](./knowledge/video-retention-engineering.md)**: Blueprint video shorts viral (The 3-Second Hook & timeline snapping milidetik).
* **[knowledge/web3-client-architecture.md](./knowledge/web3-client-architecture.md)**: Blueprint Pure Client-Side Web3 Terminal & anti SSR hydration mismatch.
* **[knowledge/skill-modernization-tracker.md](./knowledge/skill-modernization-tracker.md)**: Backlog lintas gelombang modernisasi skill berprotokol Internet Research-First (Wave 1 Database + Supabase selesai; Wave 2-5 Backend/Frontend/QA/AI-Video dijadwalkan bertahap).
* **[knowledge/upstream-repos-registry.md](./knowledge/upstream-repos-registry.md)**: Daftar induk permanen seluruh 42 repo GitHub/open-source upstream (URL resmi, lisensi, lokasi clone `~/` vs `skills/`, dan perintah `git clone`/install penuh).
* **[knowledge/saas-agentic-office-blueprint.md](./knowledge/saas-agentic-office-blueprint.md)**: Master Blueprint SaaS *Agentic Office OS* (24 karakter manusia halus di 4 zona kantor 3D, arsitektur Swappable Skin Style 1 VRoid <-> Style 2 Semi-Realistis + Mixamo Rp 0, Mission Control OODA, Asset Forge, skema Supabase, & roadmap MVP).
* **[04-case-bank/](../04-case-bank/)**: Long-term organizational memory (35 kasus produksi terverifikasi).

---

## 5. Keahlian Khusus (*On-Demand Skills*)
Framework ini diperkuat oleh 83 skill terdaftar di `skills/` dan `.agents/skills/`:
* **[skills/database-architect/SKILL.md](./skills/database-architect/SKILL.md)**: Arsitektur database modern, akurasi ACID, & optimasi `GET` relasional lintas engine (PostgreSQL 17/18 + Supabase, MySQL 8.4 LTS / MariaDB, SQLite WAL, & ORM Eloquent/Prisma/Drizzle/SQLAlchemy): anti-N+1/anti-Cartesian, `LATERAL JOIN`, Keyset pagination, Covering/Partial/Functional Indexes, UUIDv7, Views/MVs/SPs/Triggers, RLS initPlan, protokol **Internet Research-First**, & auditor lokal `sql_audit.py`.
* **[skills/supabase/SKILL.md](./skills/supabase/SKILL.md)**: Platform & **Storage Buckets Supabase** (`supabase/agent-skills` MIT v0.1.2 + ekstensi hub): Private/Public Buckets dokumen & gambar, Signed URLs & Signed Upload URLs, `storage.objects` RLS + aturan upsert `INSERT+SELECT+UPDATE`, TUS resumable (>6 MB), S3 protocol, Image Transformations, Auth/`@supabase/ssr` (`getClaims`/`getUser`), Edge Functions, Realtime, `pg_cron`/`pgmq`, IPv4 pooler `6543`, CLI/MCP, live `changelog.md`, & auditor lokal `supabase_audit.py`.
* **[skills/lemo-opuscar/SKILL.md](./skills/lemo-opuscar/SKILL.md)**: Studio film pendek berbasis kode resmi **Lemo-Opuscar v2.0** (`lemomo-ai/lemo-opuscar`, kode MIT / docs CC BY-NC 4.0 + izin film komersial & klien): **99 gaya film dalam 15 kategori**, `DIRECTOR.md`, `TECHNIQUE.md`, `MY-STYLES.md` (`~/lemo-my-styles/`), sparse library di `~/lemo-opuscar`, `scripts/setup.sh`, `AGENTIC_ROUTING.md`, & CLI `lemo_helper.py`.
* **[skills/earshot/SKILL.md](./skills/earshot/SKILL.md)**: Mesin SFX, foley, ambience, & audio-listening CPU-only (`Leonxlnx/earshot` v1.0, **100% MIT + CC0** aman komersial/SaaS): 922 desain suara, set `ui`/`game`/`arcade`/`film` + howler.js sprites, `earshot build` + 99 resep, 252 film SFX bank (`sfx`/`kit`), `forge`/`fit`, 20 MCP tools, sub-modul `modules/real-sound/` (33 file), & CLI `earshot_helper.py`.
* **[skills/voxcpm/SKILL.md](./skills/voxcpm/SKILL.md)**: TTS multibahasa bebas-tokenizer **VoxCPM2** (`OpenBMB/VoxCPM`, 2B, 48kHz studio, 30 bahasa incl. Indonesia/Melayu, 100% Apache-2.0): Voice Design dari deskripsi teks, Controllable & Ultimate Cloning, timestamps, LoRA/SFT fine-tuning, `vLLM-Omni` (`/v1/audio/speech`), `Nano-vLLM`, `llama.cpp-omni` GGUF, & CLI `voxcpm_helper.py`.
* **[skills/rea-video/SKILL.md](./skills/rea-video/SKILL.md)**: Forensik reverse-engineering video shot-per-shot (`JuneYaooo/rea-video`, Apache-2.0): klasifikasi live/AI/avatar/3D/code/screen recording/mixed, lighting & daftar alat, stem vokal/musik/SFX, caption SRT/ASS, bedah trik sulap/momen kunci (`moments`), paket berlapis `VIDEO.md` + `report.html`/PDF, rencana remake per model, & CLI `videomd_helper.py`.
* **[skills/make-an-anime/SKILL.md](./skills/make-an-anime/SKILL.md)**: Studio produksi anime AI multi-shot hingga episode penuh via Fal.ai (`makevoid/claude-make-an-anime`, MIT, wajib `plan:approve` & env `FAL_AI_API_KEY`): GPT Image 2.6 sheets/keyframes, MiniMax H3 Max / Seedance 2.5 US dengan receipt caching, ElevenLabs Eleven v4 voices/Music v2.5/SFX v3, p5 overlays, Ruby CLI `mv.rb` + MCP `mcp.rb`, 15 referensi, 4 contoh produksi, & `preflight_check.py`.
* **[skills/remocn/SKILL.md](./skills/remocn/SKILL.md)**: Katalog & workflow produksi video Remotion berbasis 900+ komponen modular MIT (`Remocn/remocn`, `npx shadcn@latest add @remocn/<name>`): 4 workflow (`video`, `changelog`, `add`, `setup`), 2 agen (`video-director` & `scene-reviewer`), 10 arketipe, aturan Craft anti-slop, MCP hosted `https://remocn.dev/mcp`, & helper CLI lokal `remocn_catalog.py`.
* **[skills/brief2mp4/SKILL.md](./skills/brief2mp4/SKILL.md)**: Pipeline text-to-video berbasis kode (`qualixar/brief2mp4` v0.8.0, MIT) dari `BRIEF.md` ke `final.mp4` + `REPORT.md` berbukti: HyperFrames/Three.js/Blender/FFmpeg, **Film Mode** (`film.py`, dokumenter wajib sitasi sumber + peta Natural Earth offline), **Character Kit** 6 skin + lip-sync (`character_project.py`), **82 Art Forms** (`art_route.py`), self-check ketat (`check_delivery.sh`, `check_clutter.py`, `ocr_sweep.sh`, `contact_sheet.sh`), & 3D/Edit Pack opsional.
* **[skills/instagram-agent/SKILL.md](./skills/instagram-agent/SKILL.md)**: Kit operasional Instagram 13 modul write-only (`Jakeschincariol/instagram-agent-skill`, MIT, 0 API key, 6 skrip Python stdlib di `modules/`): `ig-reel` (`hookscore.py`, `beats.py`, 26 formula hook), `ig-viral` (`swipe.py`), `ig-caption` (`caption.py`, box 125-karakter & batas 5 hashtag), `ig-human` (`humanize.py`, `detect.py`, `slop.json`), `ig-profile` (rubrik 100 poin), `ig-carousel`, `ig-story`, `ig-plan`, `ig-comment`, `ig-reply`, `ig-dm`, `ig-repurpose`, & `ig-audit`.
* **[skills/motion-video-production/SKILL.md](./skills/motion-video-production/SKILL.md)**: Pipeline produksi video motion graphics, promo & karakter 15-90 detik ber-gate 7 tahap (`unclejobs-ai/motion-video-skill`, MIT): `harness/gate.py`, pre-render `carry` probe & template `wordcut` Remotion, dual engine Remotion & HyperFrames, editor timeline browser `edit.json` (`timeline/`), analisis referensi OpenCV, 29 gotchas, & `verify.sh` (`qa/VERIFY.md`).
* **[skills/audio8-tts/SKILL.md](./skills/audio8-tts/SKILL.md)**: Model TTS & zero-shot voice cloning ringkas (`Edge0-AI/Audio8_TTS`): `0.6B Realistic Air` 23 bahasa incl. Indonesia/Melayu (Apache-2.0, CUDA/SGLang Omni `:8010`/`llama.cpp` GGUF `:8080`) & `0.1B` CPU ONNX INT8 (`:8024`, Audio8 Community License v1.0), plus helper CLI `audio8_helper.py` (chunk <=150 karakter, cek WAV referensi, pemilih runtime & probe server).
* **[skills/ffmpeg-skill/SKILL.md](./skills/ffmpeg-skill/SKILL.md)**: Engine editing video & audio lokal deterministik (`kajisho5/ffmpeg-skill` v4.34.0, MIT, 41 skrip Python stdlib tanpa dependency): probe, cut lossless, silence/filler removal, reframe 9:16, caption karaoke, HDR->SDR, loudness EBU R128, sync/multicam, 10 template delivery (`render.py`), verifikasi (`check.py`/`look.py`), review HTML lokal, & MCP server (`mcp/server.py`).
* **[skills/clipy/SKILL.md](./skills/clipy/SKILL.md)**: Perekam layar AI-native & pembaca video ke format **AREC v1.4** (`clipy-recorder/clipy`, Apache-2.0, `@clipy/cli`): tonton YouTube/Loom/video lokal, rekam layar/halaman headless menjadi `recording.arec` (transkrip, timestamp, momen kunci & screenshot FFmpeg), serta helper lokal `arec_inspect.py`.
* **[skills/shot-director/SKILL.md](./skills/shot-director/SKILL.md)**: Penyutradaraan & bahasa kamera film tool-agnostic (`AustinZ21/cinematic-skills`, MIT): 22 gerakan kamera, 9 pasangan look-alike, spesifikasi shot 6 lapis, beat-grid clocks, arahan ruang-waktu ala Nolan, template prompt (Sora/Veo/Kling/HyperFrames/Remotion/Blender), & format review cut.
* **[skills/still-to-film/SKILL.md](./skills/still-to-film/SKILL.md)**: Pipeline konversi gambar diam menjadi film ber-parallax nyata (`AustinZ21/cinematic-skills`, MIT): kamera WebGL2 `depthshot.js` + template HyperFrames, 4x upscale & depth (`prep_plate.py`), mask air/energi & starfield, rute Blender CG/`footage-as-light`, serta finishing & QA (`finish.py`, `flash_check.py`, `contact_sheet.py`).
* **[skills/video-shotcraft/SKILL.md](./skills/video-shotcraft/SKILL.md)**: Produksi video promo produk sinematik berbasis Remotion (React/TSX) dari screenshot halaman nyata (`Vincentwei1021/video-shotcraft`, Apache-2.0): 124 kartu resep / 150 shot, template Ink Press, Freesound SFX (`sfx-source.py`), beat-sync BGM, Motion Workbench (`:5198`), ekspor JianYing/Upload-Post, & runtime penuh di `~/video-shotcraft`.
* **[skills/comfyui/SKILL.md](./skills/comfyui/SKILL.md)**: Engine graf node modular AI media (`Comfy-Org/ComfyUI` v0.46.0, core GPL-3.0): generasi gambar/video/audio/3D/vision, HTTP/WebSocket API (`:8188`), `extra_model_paths.yaml`, mode `--offline`, troubleshooting DynamicVRAM, serta helper CLI lokal `comfyui_helper.py` (probe server, validasi API vs UI workflow JSON, ekstraksi workflow PNG).
* **[skills/defensive-security-review/SKILL.md](./skills/defensive-security-review/SKILL.md)**: Audit keamanan kode defensif & triage internal untuk kode milik sendiri (pendamping `security-engineer` & `rules/40-security-rbac.md`): *trust-boundary review*, 7-Point Defensive Triage Gate, remediasi aman multi-stack, serta redaktor secret/PII `scripts/redact_audit_log.py`.
* **[skills/edge0/SKILL.md](./skills/edge0/SKILL.md)**: Framework inferensi streaming MoE lokal (`Edge0-AI/Edge0` v0.3.2): `edge0-infer` + `edge0-strata` untuk `Edge0-145B`/`120B`/`35B`, SSD expert offload (`--mmap-experts`, `--resident-budget-gib`), server OpenAI/Anthropic-compatible (`localhost:8000/v1`), LAN `--api-key-file`, serta helper CLI lokal `edge0_client_check.py`.
* **[skills/posewear/SKILL.md](./skills/posewear/SKILL.md)**: Galeri referensi visual 12 koleksi (pose, depth-pose berpasangan, kostum, potret, ekspresi, gaya rambut, latar, pencahayaan, properti, furnitur) & komposer brief gambar via MCP `posewear_*` + local workbench ComfyUI/`sd-cpp` di `~/posewear`.
* **[skills/mocha/SKILL.md](./skills/mocha/SKILL.md)**: Penggantian karakter video AI end-to-end tanpa pose/depth per-frame (CVPR 2026, Wan2.1-T2V-14B): 1 mask frame-0 + 1-2 foto referensi via ComfyUI `WanVideoWrapper` / Cloud GPU CLI + helper persiapan lokal `prepare_mocha_job.py`.
* **[skills/unslop/SKILL.md](./skills/unslop/SKILL.md)**: Redline UI makeover 9-pass (`@heydamir`, CC BY 4.0) untuk mengubah antarmuka AI/vibecoded menjadi desain berkarakter produk, dilengkapi aturan RTL, `snapshot.mjs` untuk snapshot URL live, dan `story.mjs` untuk video morphing redline (melengkapi filter `antislop`).
* **[skills/logo-design/SKILL.md](./skills/logo-design/SKILL.md)**: Desain logo & identitas merek SVG profesional (brief, 8 tipe mark, koreksi optis, 9 skrip Python `svg_audit.py`/`concept_sheet.py`/`preview_sheet.py`/`presentation_board.py`/`export_variants.py` + katalog 1.432 logo referensi di `~/logo-design-skill`).
* **[skills/pixelfx/SKILL.md](./skills/pixelfx/SKILL.md)**: 244 efek VFX & animasi pixel-art prosedural berbasis kode (`patch-gg/pixelfx` v0.3.1, MIT): dual color+light buffer, 3D acting hitstop/shake, ekspor sprite sheet PNG+JSON Aseprite untuk Phaser/Godot/Unity/Three.js, dan tools zero-dependency di `~/pixelfx`.
* **[skills/code-animation-prompts/SKILL.md](./skills/code-animation-prompts/SKILL.md)**: Pustaka 341 prompt gaya animasi kode (10 seri A-G/M/K/Z/H/L/V/X/R/O) dengan skrip pencarian `styles.py`, eksportir deterministik `window.renderAt(t)` (`render_video.py`), serta arsip visual 196 stills & picker HTML offline di `~/code-animation-prompts`.
* **[skills/habblaud/SKILL.md](./skills/habblaud/SKILL.md)**: Kantor virtual pixel-art lokal (`http://localhost:4747`) untuk memantau sesi Claude Code & Codex secara real-time via SSE (subagen, background shell timers, kuota 5h/mingguan, event GitHub PR/CI, Day Timelapse, My Day analytics, live terminal, mod/hook lokal; aplikasi standalone di `~/habblaud`).
* **[skills/diorama/SKILL.md](./skills/diorama/SKILL.md)**: Playbook & code kit Three.js diorama miniatur interaktif (`@sloemo/diorama` v5.7.0): 3 preset visual (`pixel`, `stroked-toon`, `pixel-stroke`), riset & lisensi aset komersial (`DESIGN.md`, `SOURCES.md`, `CREDITS.md`), mode narasi & inspeksi edukasi, animasi deterministik `f(t)`, dan 8 skrip QA visual Playwright (`frames.mjs`, `audit.mjs`, `shoot.mjs`).
* **[skills/reelmimic/SKILL.md](./skills/reelmimic/SKILL.md)**: Suite kloning gaya video referensi & animasi 2D artistik berbasis kode (`video-clone` + Motion Score compiler, 6 engine 2D: cat air `painted-animation` p5.brush, `anime-cel`, `crayon-storybook`, `pixel-art`, `paper-cutout`, `whiteboard`, plus `music-to-video` beatgrid & `blender-product-film`).
* **[skills/webbrain/SKILL.md](./skills/webbrain/SKILL.md)**: Delegasi tugas ke sesi browser Chrome/Edge nyata yang sudah login (cookies/SSO/MFA aktif) via `@webbrain/mcp-server` (`webbrain_run`, `webbrain_extract` JSON Schema, approval-gated `Act`, `/watch`, `/workflow`, `/teach`, dan Vision mode).
* **[skills/openmotion/SKILL.md](./skills/openmotion/SKILL.md)**: Alternatif open-source Claude Motion & CapCut (Visual Timeline Studio + MCP `openmotion_*`, standar `Motion.md` & 300+ template brand film, Motion Package v0.2, BYOK Multimodal Gateway, dan import HyperFrames ZIP).
* **[skills/showtime/SKILL.md](./skills/showtime/SKILL.md)**: Studio video 100% lokal tanpa cloud API key (voice-over Kokoro/Piper/Supertonic lokal, developer videos `pr-video`/`release-video`/`recap`/`repro`, data story CSV/PDF/Manim math, audio-synced `xray`, video kuis interaktif HTML offline, dan `showtime qa` visual + hearing pass).
* **[skills/hypit/SKILL.md](./skills/hypit/SKILL.md)**: Sistem kloning & produksi video viral berbasis bahasa deklaratif SVML/SVS/SVRun tertambat kata (*word-anchored*) untuk multi-varian UGC/iklan, podcast split-screen, tierboard, dan street interview (`@hypit/hypit`).
* **[skills/ohmygame-studio/SKILL.md](./skills/ohmygame-studio/SKILL.md)**: AI Game Studio MCP workflow (Design & Asset Canvas, generasi aset game 2D/3D/rig/audio, multiplayer rooms/saves/leaderboards, playable interactive stories, plugin SDK, dan playtest otomatis `game_use`).
* **[skills/herk-edit-kit/SKILL.md](./skills/herk-edit-kit/SKILL.md)**: Suite post-production rekaman *talking-head* & footage nyata (`cut-silences`, `cut-mistakes` review-gated, `edit-video`, Reels/Shorts 9:16 `short-form-edit`, `video-storytelling`, dan `motion-showreel` 120-130 BPM).
* **[skills/hyperframes/SKILL.md](./skills/hyperframes/SKILL.md)**: Editor & engine video HTML-native **HyperFrames v0.10.15+** (`heygen-com/hyperframes`, Apache-2.0): 9 modul resmi (`hyperframes`, `hyperframes-cli`, `hyperframes-registry` ~450 blok, `media-use` + 19 SFX `.mp3`, `reverse-any-video`, `style-sampling`, `figma`, `slideshow`, `remotion-to-hyperframes`) + `video-beats`, `frame.md`, AWS Lambda, & `hyperframes_helper.py`.
* **[skills/motlab/SKILL.md](./skills/motlab/SKILL.md)**: Studio produksi video berbasis kode HTML `<canvas>` (`renderAt(t)`), web viewer frame-by-frame dengan catatan revisi visual (`selection.json`), manajemen versi, talking-head cutter, dan render cepat WebCodecs 4K MP4.
* **[skills/motlab-assets/SKILL.md](./skills/motlab-assets/SKILL.md)**: Pabrik kit aset visual reusable berbasis kode (ikon, ilustrasi, karakter 2D rig, transisi, objek 3D PBR) berformat PNG transparan + SVG atau GLB/FBX/OBJ.
* **[skills/archify/SKILL.md](./skills/archify/SKILL.md)**: Diagram interaktif mandiri (*standalone HTML*) dan One-Page Explainer (10 tipe diagram: architecture, workflow, sequence, dataflow, lifecycle, ERD, class, tree, timeline, waterfall), path tracing, dark/light theme, ekspor image/SVG/WebM, dan verifikasi CLI (`node bin/archify.mjs finalize`).
* **[skills/stack-diagram/SKILL.md](./skills/stack-diagram/SKILL.md)**: Diagram arsitektur cloud, monorepo, dan system layout dengan logo resmi vendor (AWS, GCP, Azure, K8s, svgl, devicon), orthogonal arrow routing, dan output self-contained HTML/PNG/TSX.
* **[skills/teardown/SKILL.md](./skills/teardown/SKILL.md)**: Simulator 3D mesin interaktif offline single-file HTML, exploded view / cutaways, kinematic linkages, live telemetry HUD panels, dan 60fps video capture via Playwright & Three.js.
* **[skills/motionmaxxing/SKILL.md](./skills/motionmaxxing/SKILL.md)**: Looksmaxxing for motion graphics: mengubah video AI slop menjadi film berkualitas senior motion designer (seek-safe GSAP, Three.js 3D hero objects, Mog Check G0-G5, dan render lokal frame-by-frame via Chrome & FFmpeg).
* **[skills/excel-export/SKILL.md](./skills/excel-export/SKILL.md)**: Pembuatan spreadsheet berkecepatan tinggi dengan FastXlsxWriter dan ReportExporter.
* **[skills/agentic-ai/SKILL.md](./skills/agentic-ai/SKILL.md)**: Master Multi-Agent Orchestration & Governance System (OODA loop).
* **[skills/antislop/SKILL.md](./skills/antislop/SKILL.md)**: Filter kualitas anti-AI-slop (38 aturan absolut, Liveliness Toolkit, Delivery Gate).
* **[skills/3d-configurator-simulator/SKILL.md](./skills/3d-configurator-simulator/SKILL.md)**: WebGL Three.js, Draco compression, dan biomechanical simulation.
* Serta modul UI enterprise lainnya: `shadcn-ui`, `magic-ui`, `21st-dev`, `react-bits`, `untitled-ui`, `animate-ui`, dan `motion`.

---

## 6. Template Stubs Boilerplate (*Scaffolding*)
Gunakan template standar di `.agents/stubs/` untuk mempercepat pembuatan kode sesuai arsitektur 4-layer:
* `stubs/controller.stub`: Controller ramping (Thin Controller) terintegrasi FormRequest & permission check.
* `stubs/service.stub`: Service layer dengan transaksi database aman (`DB::beginTransaction()`).
* `stubs/repository.stub`: Repository layer dengan isolasi kueri Eloquent dan eager loading.
