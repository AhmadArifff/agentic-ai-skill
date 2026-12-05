# AGENTS.md: Multi-Agent Orchestration & Governance System (Agentic AI)

> **Universal Agentic Entry File**: File ini dibaca secara otomatis pada setiap prompt baru dan awal sesi percakapan (*session start*) di lingkungan Antigravity, Claude Code, Codex, dan Cursor untuk memastikan seluruh agen mematuhi tata kelola arsitektur, 4-tier hirarki peran, 83 katalog skill, serta basis pengetahuan 3D WebGL Configurator & Prosthesis Simulator.

---

## 1. Arsitektur & Filosofi Sistem (OODA Loop)

Framework ini mengadopsi siklus **OODA (Observe -> Orient -> Decide -> Act)** dengan pemisahan peran secara tegas antara pelaksana (**Builder**) dan penguji (**Reviewer**) guna mengeliminasi *echo-chamber hallucination*.

### 4-Tier Hirarki Peran (24 Spesialis) & 16 Expert Personas DNA:
1. **Generalist Tier (Koordinasi & Dekomposisi)**:
   - `triage-router`: Gerbang utama penerima instruksi (*Single Door Policy*), didukung persona **Jeff Bezos** (Working Backwards) & **Paul Graham** (Relentless Execution).
   - `problem-decomposer`: Memecah problem menjadi sub-task independen, acceptance criteria, dan dependensi terstruktur.
   - `goal-tracker`: Single Source of Truth, mengunci constraint yang sudah disepakati (`established_constraints`), melacak status sub-tugas agar agen tidak mengalami *context drift* ([`skills/goal-tracker/SKILL.md`](./skills/goal-tracker/SKILL.md)).
   - `domain-retriever`: Menarik konteks arsitektur dari codebase menggunakan knowledge graph ([`skills/graphify/SKILL.md`](./skills/graphify/SKILL.md)), didukung persona **Ben Thompson** (Aggregation Theory).
   - `context-state-pruner`: Memangkas noise konteks obrolan panjang tanpa menghilangkan esensi arsitektural.
   - `synthesis-voice`: Merangkum output multi-agen menjadi respon akhir yang kohesif, ramah, dan solutif.
2. **Specific Tier — Builders (Pelaksana Teknis)**:
   - `backend-engineer`: Desain API, skema DB, Redis atomic locking, auth, guard clauses, dan result pattern ([`skills/backend/SKILL.md`](./skills/backend/SKILL.md)), didukung persona **Werner Vogels** (Design for Failure) & **DHH** (The Majestic Monolith).
   - `frontend-engineer`: Dual-ekosistem Next.js & Vue 3 / Nuxt 3, UI/UX Pro Max, Tailwind, WebSockets, Creative Suite, dan WebGL 3D ([`skills/frontend/SKILL.md`](./skills/frontend/SKILL.md)), didukung persona **Matias Duarte** (Material Metaphor) & **Alan Cooper** (Goal-Directed).
   - `ui-ux-designer`: Hierarki visual, micro-interactions, motion personality, dan design DNA ([`skills/design-dna/SKILL.md`](./skills/design-dna/SKILL.md), [`skills/paint/SKILL.md`](./skills/paint/SKILL.md), [`skills/cast/SKILL.md`](./skills/cast/SKILL.md)), didukung persona **Don Norman** (Affordance & Mental Models).
   - `ml-vision-engineer`: Spesialis Machine Learning, Deep Learning, dan Computer Vision: clustering, classification, YOLOv8/v11, ONNX INT8 quantization, FastAPI backend, dan in-browser WebGPU ([`skills/ml-vision/SKILL.md`](./skills/ml-vision/SKILL.md)).
   - `web3-blockchain-architect`: Pure Client-Side terminal, Solana Web3.js & Anchor, anti-hydration mismatch Next.js, zero-secret-leak, dan resilient RPC fallback ([`01-roles/builders/web3-blockchain-architect.md`](./01-roles/builders/web3-blockchain-architect.md)), didukung persona **Anatoly Yakovenko** (High-Throughput Concurrency).
   - `multimedia-video-engineer`: Otomasi pemotongan video Shorts 9:16, timeline interaktif presisi milidetik, audio waveform snapping, dan The 3-Second Hook ([`01-roles/builders/multimedia-video-engineer.md`](./01-roles/builders/multimedia-video-engineer.md)), didukung persona **MKBHD** & **Casey Neistat** (Retention Pacing).
   - `copywriter`: Copy deck, voice, mikrocopy humanis, dan penempatan nilai pasar, didukung persona **Seth Godin** (The Purple Cow).
   - `ai-engineer`: Arsitektur prompt terstruktur, alokasi token budget, skema JSON tool calling, dan isolasi prompt injection.
3. **Specific Tier — Reviewers (Penguji Kualitas & Ketahanan — No Self-Review)**:
   - `qa-engineer`: Boundary testing, concurrency/race condition test, automated E2E browser testing ([`skills/qa/SKILL.md`](./skills/qa/SKILL.md), [`skills/playwright/SKILL.md`](./skills/playwright/SKILL.md), [`skills/playwright-skill/SKILL.md`](./skills/playwright-skill/SKILL.md)), didukung persona **James Bach** (Testing is not Checking).
   - `security-engineer`: Validasi OWASP Top 10, sanitasi input, rate limiting, auth token rotation, dan secret leaks prevention.
   - `product-manager`: Keselarasan sasaran produk (PRD) dan pencegahan scope creep, didukung persona **Jeff Bezos** (PR/FAQ & Flywheel).
   - `business-sales-manager`: Viabilitas komersial, funnel penjualan, dan monetisasi, didukung persona **Aaron Ross** (Predictable Revenue) & **Patrick Campbell** (Value-Based Pricing).
   - `user-test-professional`: Evaluasi 10 Prinsip Heuristik Nielsen Norman, beban kognitif, dan friksi aksesibilitas WCAG AA.
   - `data-cross-verifier`: Verifikasi angka, integritas sitasi matematika/data, dan pencegahan halusinasi data fiktif.
   - `code-reviewer`: Kepatuhan clean code, modularitas, error handling, dan higienitas komentar.
4. **Governance & Metacognitive Tier**:
   - `policy-schema-enforcer`: Gerbang penegak aturan skema JSON/YAML, token audit, dan verifikasi Mandatory Delivery Gate, didukung persona **Kelsey Hightower** (Automation First, Zero-Magic).
   - `tech-critic`: Devil's advocate independen, menantang asumsi, mendeteksi fallacy, memeriksa halusinasi, dan mengawasi dual-approval Case-Bank ([`skills/tech-critic/SKILL.md`](./skills/tech-critic/SKILL.md)), didukung persona **Charlie Munger** (Inversion & Pre-Mortem).
   - `deadlock-fallback-resolver`: Pemutus loop tanpa akhir (*circuit breaker*) dan strategi *graceful degradation*.
   - `escalation-gate`: Pencegat aksi destruktif untuk meminta klarifikasi pengguna (*Human-in-the-Loop*).

---

## 2. Aturan Operasional Utama & Guardrails

1. **Single Door Policy**: Pengguna cukup memberikan instruksi alami; `triage-router` yang mengorkestrasi agen-agen spesialis di latar belakang.
2. **Reviewer Independence (No Self-Review)**: Builder tidak boleh mereview kodenya sendiri. Setiap artefak wajib melalui verifikasi independen oleh Reviewer (`qa-engineer` atau `tech-critic`).
3. **Circuit Breaker Loop Pengerjaan Ulang**: Jika suatu task mengalami revisi $\ge$ 3 kali berturut-turut pada siklus QA-Builder, hentikan proses otomatis dan minta klarifikasi langsung kepada pengguna (*Human-in-the-Loop*).
4. **Session State Consistency**: Selalu periksa dan sinkronkan status `active_goal` dan sub-tugas pada `goal-tracker` agar percakapan panjang tidak mengalami *context drift*.
5. **Kedaulatan Aturan Lokal (*Local Rules Precedence*)**: Jika pengguna menyediakan file aturan proyek (`DESIGN.md`, `RULES.md`, atau template komponen internal), sistem **100% mematuhi aturan lokal tersebut** dan mem-bypass katalog skill visual luar. Filter kualitas (*anti-slop* dan QA) tetap aktif sebagai penjaga stabilitas fungsional.
6. **Visual-First Engineering & Visual Anchor Protocol**: Dilarang keras melakukan *blind slicing* pada tugas antarmuka UI. Agen wajib menyajikan ASCII Wireframe di tahap review, mengklarifikasi Jangkar Referensi (Metode A screenshot di `scratch/ui-references/`, Metode B kiblat desain Untitled UI/Stripe, atau Metode C AI mockup), serta mengaktifkan skill spesifik sebelum koding ([`rules/32-visual-first-engineering.md`](./rules/32-visual-first-engineering.md)).

---

## 3. Basis Pengetahuan Khusus: 3D Frontend Configurator & Biomechanical Simulator

Sistem ini diperkaya secara bawaan dengan pengetahuan rekayasa 3D WebGL tingkat tinggi:

- **Tags Utama**: `Three.js` | `WebGL` | `3D` | `Simulator` | `Configurator` | `Prosthesis` | `Interactive` | `Draco` | `HTML`
- **Skill Terdaftar**: [`skills/3d-configurator-simulator/SKILL.md`](./skills/3d-configurator-simulator/SKILL.md)
- **Verified Production Pattern**: [`04-case-bank/cases/case-20261002-3d-interactive-prosthesis-configurator.yaml`](./04-case-bank/cases/case-20261002-3d-interactive-prosthesis-configurator.yaml)

### Pilar Pengetahuan 3D Interaktif:
1. **Pipeline Kompresi Geometri Draco (`DRACOLoader` + `GLTFLoader`)**:
   - Mengompresi buffer vertex positions, normals, dan UV hingga **85%–95% lebih kecil** (memotong aset 50MB menjadi 2MB–3MB).
   - Menjalankan multi-threaded WebAssembly worker threads (`https://www.gstatic.com/draco/versioned/decoders/1.5.7/` atau lokal `./draco/`).
   - Pemuatan asinkron non-blocking dengan progress callback reaktif.
2. **Domain Pemodelan Prostesis & Simulasi Biomekanik**:
   - Anatomi komponen modular: *Limb Socket* (silicone liner), *Pylon/Strut* (titanium frame), *Knee Hinge Unit* (polycentric 4-bar linkage), dan *Dynamic Response Foot/Hand Blade*.
   - Rantai kinematika & Range of Motion (ROM): Fleksi lutut (-2° s.d 130°), ankle dorsiflexion/plantarflexion, dan simulasi siklus melangkah (*gait cycle simulation*).
   - Material PBR fotorealistik: Carbon Fiber twill weave, Grade 5 Aerospace Titanium, Medical-Grade Silicone translucent, dan Anodized Aluminum accents.
3. **Interaktivitas HTML5 & WebGL Hybrid**:
   - Pemisahan bersih antara kanvas WebGL (Three.js) dan overlay HUD DOM HTML5 (`z-index: 10`, `pointer-events: none` pada kontainer, `pointer-events: auto` pada panel kontrol).
   - Exploded View: Pemisahan aksial komponen modular sepanjang sumbu normal untuk inspeksi teknis perakitan.
   - Raycasting presisi: Part selection, hover emissive pulse, dan tooltip 3D yang diproyeksikan ke koordinat layar 2D (`vector.project(camera)`).
   - Pengendalian kamera: `OrbitControls` dengan pembatasan polar angle (`maxPolarAngle = Math.PI / 2 + 0.1`) agar kamera tidak menembus lantai ground shadow.
4. **Resiliensi Kinerja & Bebas Memory Leak**:
   - Batasi `devicePixelRatio` maksimal 2.0 untuk performa mulus 60-120fps di layar mobile.
   - Wajib memanggil `.dispose()` pada geometry, material, dan texture lama saat pertukaran modul prostesis.

---

## 4. Katalog 83 Skill Terdaftar (Workspace & Global Config)

Seluruh agen dapat memanfaatkan 83 skill terdaftar di `skills/` dan `~/.gemini/config/skills/` secara *on-demand (progressive disclosure)*:

1. **Creative UI, Motion & Video Production Suite**:
   - `21st-dev`: Registry komponen Design Engineers (spotlight cards, magnetic buttons, dock bar via `npx shadcn add "https://21st.dev/r/..."`).
   - `react-bits`: 100+ animasi kreatif React & GSAP (DecryptedText, ShinyText, Aurora/Hyperspeed, 3D card tilt via `npm install gsap @gsap/react`).
   - `animejs`: Engine animasi JavaScript ringan untuk SVG path drawing, morphing, dan timeline 120fps via `npm install animejs`.
   - `untitled-ui`: Arsitektur UI enterprise berbasis Untitled UI (metric KPI cards, application shell, accessible data tables via `npx untitledui@latest init`).
   - `animate-ui`: Komponen animasi interaktif Animate UI & shadcn (sliding tabs `layoutId`, glowing pulse buttons via `npx shadcn@latest init -d --yes`).
   - `shadcn-ui`: Arsitektur komponen enterprise berbasis Radix UI headless, CVA variant system, dan Tailwind tokens.
   - `magic-ui`: 50+ komponen animasi premium (Bento Grid, Marquee, Particles, Border Beam).
   - `motion`: Animasi GPU-accelerated micro-animations, layoutId transitions, dan gesture spring physics.
   - `motionmaxxing`: Art direction & looksmaxxing for motion graphics (GSAP runtime seek-safe, kurva gerak terukur, Mog Check G0-G5, VO ElevenLabs, dan critique film agar bebas AI slop).
   - `motlab`: Engine produksi video berbasis kode HTML `<canvas>` (`renderAt(t)`) tanpa AI video generator, lengkap dengan web viewer frame-by-frame, catatan revisi visual langsung di frame (`selection.json`), cut jeda talking-head, dan render cepat WebCodecs hingga 4K MP4 (saling melengkapi dengan `motionmaxxing`, `herk-edit-kit`, dan `teardown`).
   - `motlab-assets`: Pembuatan kit aset visual reusable berbasis kode (ikon, ilustrasi, karakter 2D dengan rig, transisi, objek 3D PBR) dalam format PNG transparan + SVG atau GLB/FBX/OBJ agar seluruh video dalam satu brand konsisten.
   - `herk-edit-kit`: Suite post-production rekaman kamera / *talking-head* (potong hening `cut-silences`, hapus salah ucap/gagap/retake secara review-gated `cut-mistakes`, editing YouTube panjang `edit-video`, Reels/Shorts 9:16 dengan validator `short-form-edit`, visual storytelling `video-storytelling`, dan showreel 120-130 BPM `motion-showreel`).
   - `hyperframes`: Editor & engine video HTML-native open-source **HyperFrames v0.10.15+** (`heygen-com/hyperframes`, 100% Apache-2.0, tanpa React): 9 modul resmi (6 Core: `hyperframes`, `hyperframes-cli`, `hyperframes-registry` ~450 blok/komponen, `media-use` + 19 SFX `.mp3`, `reverse-any-video`, `style-sampling` 5 seri; 3 On-Demand: `figma`, `slideshow` presenter mode, `remotion-to-hyperframes`) + `video-beats` kompatibel `herk-edit-kit`, `frame.md`, AWS Lambda render, & CLI `scripts/hyperframes_helper.py`.
   - `hypit`: Sistem produksi & kloning video viral berbasis bahasa deklaratif SVML/SVS/SVRun tertambat kata (*word-anchored*) untuk multi-varian UGC/iklan (swap host/produk/bahasa, ranking tierboard, podcast split-screen, street interview, opsional AI generatif atau murni code-rendered via `@hypit/hypit`).
   - `showtime`: Studio video 100% lokal tanpa cloud API key (voice-over lokal Kokoro/Piper/Supertonic 30+ bahasa, developer videos `pr-video`/`release-video`/`recap`/`repro`, data story CSV/PDF/Manim math explainers, audio-synced mechanical/musical `xray`, video kuis HTML offline interaktif, serta `showtime qa` visual + hearing pass + phone safe-zone; engine lokal di `~/showtime`).
   - `openmotion`: Alternatif open-source Claude Motion & CapCut berbasis Visual Timeline Studio Editor (React + CodeMirror + Dockview + MCP `openmotion_*`), standar `Motion.md` & Motion Package v0.2 untuk reverse-engineering/remake brand film dari 300+ template, BYOK Multimodal Gateway (fal.ai, Atlas Cloud, Suno, Seedance, Eleven v4), serta import proyek HyperFrames ZIP.
   - `reelmimic`: Suite kloning gaya video referensi & animasi 2D artistik berbasis kode (ekstraksi ritme/kamera/BPM `video-clone` + Motion Score compiler tanpa menyalin footage sumber, 6 engine 2D murni: cat air `painted-animation` p5.brush, `anime-cel`, `crayon-storybook`, `pixel-art` 480x270, `paper-cutout` 12fps, `whiteboard` doodle, ditambah `music-to-video` beatgrid & `blender-product-film` Cycles).
   - `code-animation-prompts`: Pustaka 341 prompt gaya animasi kode lintas 10 seri (partikel/tinta/cuaca A-G, gerak M, kartun K, gaya Tiongkok Z, tipografi majalah H, Lemo-Opuscar L, motion V, code-video X, siber/komik R, dan 98 referensi sinematografi Oscar O) dengan skrip pencarian hemat konteks (`styles.py`), template deterministik `window.renderAt(t)` + `render_video.py`, serta arsip visual lengkap (196 stills `.jpg`, picker HTML offline, 3 contoh MP4) di `~/code-animation-prompts`.
   - `mocha`: Penggantian karakter video AI end-to-end tanpa structural guidance per-frame (CVPR 2026, Wan2.1-T2V-14B, `Orange-3DV-Team/MoCha`): cukup 1 binary mask frame-0 + 1-2 foto referensi karakter via Cloud GPU CLI (`inference_mocha.py`) atau ComfyUI `WanVideoWrapper`, dilengkapi helper persiapan & validasi lokal CPU-safe (`scripts/prepare_mocha_job.py`).
   - `video-shotcraft`: Produksi video promo produk sinematik berbasis Remotion (React/TSX) dari tangkapan layar web/aplikasi nyata (`Vincentwei1021/video-shotcraft`, Apache-2.0, lisensi Remotion terpisah untuk perusahaan): 124 kartu resep / 150 shot dalam 10 kategori, template Ink Press, beat-sync BGM & Freesound SFX (`sfx-source.py`), editor visual Motion Workbench (`:5198`), ekspor opsional JianYing & Upload-Post, serta runtime penuh (`demos/`, `template/`, `workbench/`, BGM) di `~/video-shotcraft`.
   - `shot-director`: Bahasa kamera & penyutradaraan film tool-agnostic (`AustinZ21/cinematic-skills`, MIT): 22 gerakan kamera beserta contoh prompt, 9 pasangan look-alike (pan vs truck, zoom vs dolly, POV vs FPV), spesifikasi shot 6 lapis, cheat sheet per emosi/adegan, penyutradaraan waktu & ruang ala Nolan, serta format ulasan cut (kompatibel dengan Sora, Veo, Kling, Runway, HyperFrames, Remotion, Blender, & `still-to-film`).
   - `still-to-film`: Pipeline konversi gambar diam menjadi film dengan gerakan kamera nyata (`AustinZ21/cinematic-skills`, MIT, berpasangan dengan `shot-director` & `hyperframes`): 4x upscale + monocular depth (`prep_plate.py`), kamera WebGL2 depth-parallax (`assets/depthshot.js`), gerak dalam frame (mask air/energi, sprite, starfield), sisipan CG Blender / `footage-as-light`, serta skrip finishing & QA (`finish.py`, `flash_check.py`, `contact_sheet.py`).
   - `ffmpeg-skill`: Engine editing video & audio lokal deterministik berbasis 41 skrip Python stdlib (`kajisho5/ffmpeg-skill` v4.34.0, MIT, zero dependency, FFmpeg 6.1+): probe -> edit lossless (`cut.py`, `join.py`, `silence.py`, `fit.py`, `caption.py` karaoke/phrase-wrap, `overlay.py`, `graphics.py`, `color.py` HDR->SDR, `audio.py`, `sync.py`, `multicam.py`, `loudness.py`) -> 10 template delivery (`render.py`, `export.py`) -> verifikasi (`check.py`, `look.py`, `_review.py`) serta contract-derived MCP server (`mcp/server.py`, `FFMPEG_SKILL_ROOTS`).
   - `motion-video-production`: Pipeline produksi video motion graphics, promo & karakter 15-90 detik ber-gate 7 tahap (`unclejobs-ai/motion-video-skill`, MIT; Remotion terpisah 4+ orang; HyperFrames Apache-2.0): gate exit-code `harness/gate.py` (`ref`/`story`/`character`/`keyframes`/`clips`/`audio`/`edit`/`final`), analisis referensi OpenCV (`ref-analyze.py`), pre-render `carry` probe & template `wordcut` Remotion, dual engine (`engines/remotion/` & `engines/hyperframes/`), editor timeline browser `edit.json` (`timeline/serve.mjs`), 29 gotchas, & tabel `qa/VERIFY.md` (`verify.sh`).
   - `instagram-agent`: Kit operasional konten, pertumbuhan & engagement Instagram 13 modul write-only (`Jakeschincariol/instagram-agent-skill`, MIT, 0 API key, 6 skrip Python stdlib di `modules/`): skrip Reel 26 formula hook & beat sheet (`ig-reel`: `hookscore.py`, `beats.py`), riset outlier swipe-file (`ig-viral`: `swipe.py`), lint caption box 125-karakter & batas 5 hashtag (`ig-caption`: `caption.py`), carousel 1080x1350 (`ig-carousel`), Stories (`ig-story`), skor profil 100 poin (`ig-profile`), kalender mingguan (`ig-plan`), penghapus slop/em-dash/karakter tak terlihat & panel deteksi 5 cek (`ig-human`: `humanize.py`, `detect.py`), komentar/balasan/DM (`ig-comment`, `ig-reply`, `ig-dm`), repurpose (`ig-repurpose`), & post-mortem insights (`ig-audit`).
   - `brief2mp4`: Pipeline text-to-video berbasis kode yang terverifikasi baris-per-baris terhadap brief (`qualixar/brief2mp4` v0.8.0, MIT): loop `BRIEF.md` -> `SPEC.md` -> HyperFrames/Three.js/Blender/FFmpeg -> self-check (`check_delivery.sh` dengan status `RESULT: INCOMPLETE` jika alat opsional absen, `check_clutter.py`, `ocr_sweep.sh`, `contact_sheet.sh`, `bounds.py`) -> `REPORT.md`; **Film Mode** (`film.py`) dokumenter bernarasi 1-10 menit wajib sitasi URL sumber + arsip CC0/CC-BY + peta Natural Earth offline; **Character Kit** 1 rig / 15 pose / 6 skin + lip-sync (`character_project.py`, `lipsync.py`); **82 Art Forms** lintas 7 famili (`art_route.py`, `looks.js`); serta **3D Pack** (6 resep gerak Blender) & **Edit Pack** (6 ArtCraft CLI) opsional.
   - `remocn`: Katalog & workflow produksi video Remotion berbasis 900+ komponen modular MIT yang dipasang sebagai source code via `npx shadcn@latest add @remocn/<name>` (`Remocn/remocn`, MIT; lisensi Remotion terpisah untuk perusahaan 4+ orang): 4 workflow (`video`, `changelog`, `add`, `setup`), 2 agen pendamping (`video-director` & `scene-reviewer` visual QA via `npx remotion still`), 10 arketipe video (`product-demo`, `changelog`, `cli-tool-demo`, `pricing-reveal`, dll), aturan Craft anti-slop, MCP hosted read-only (`https://remocn.dev/mcp`), serta helper CLI Python zero-dependency `scripts/remocn_catalog.py` (`probe`, `search`, `info`, `check-project`, `budget` 30fps->60fps).
   - `make-an-anime`: Studio produksi anime AI multi-shot hingga episode penuh berbasis Fal.ai (`makevoid/claude-make-an-anime`, MIT, wajib `plan:approve` sebelum panggilan berbayar & rahasia `FAL_AI_API_KEY` via env/MCP `scripts/mcp.rb`): sheet karakter/lokasi & keyframe GPT Image 2.6 Sunburst, animasi kamera MiniMax H3 Max (768P default) atau Seedance 2.5 US (480p opt-in) dengan receipt caching $0 retake tanpa ubah prompt, suara karakter ElevenLabs Eleven v4 + Music v2.5 + SFX v3, overlay p5, VFX Swift Core Image opsional (macOS 14+), 4 proyek contoh lengkap, Ruby CLI `scripts/mv.rb`, & preflight zero-dependency `scripts/preflight_check.py`.
   - `rea-video`: Forensik reverse-engineering video shot-per-shot & rencana remake berbasis format terbuka `VIDEO.md` (`JuneYaooo/rea-video`, Apache-2.0): mendeteksi 11 kelas produksi (live footage + 12 setup lighting & daftar alat, AI + tag AIGC/C2PA + reverse prompt, avatar, 3D, code/Remotion, screen recording, mixed), ekstraksi caption SRT/ASS, pemisahan stem vokal/musik/SFX (UVR MDX-Net & BandIt v2), bedah trik sulap/momen kunci (`moments`), laporan `report.html`/PDF + paket berlapis `VIDEO.md`, 8 panduan Inggris `docs-en/`, 13 referensi upstream, serta helper CLI zero-dependency `scripts/videomd_helper.py` (`preflight`, `probe`, `inspect-videomd`).
   - `lemo-opuscar`: Studio film pendek 100% berbasis kode resmi **Lemo-Opuscar v2.0** (`lemomo-ai/lemo-opuscar`, kode MIT / docs CC BY-NC 4.0 + izin produksi film komersial & klien, bukan untuk bundling SaaS tanpa lisensi komersial): **99 gaya film lintas 15 kategori** (Edit & Documentary, Painting, Sketch, Traditional Crafts, Printmaking, Graphic/Type, Line Diagrams, Cartoons, Games, Film/Tape, Screens/HUD, Light/Lines, 3D/Miniature, Instruments/LiDAR/Satellite, Data/Maps), panduan `DIRECTOR.md`/`TECHNIQUE.md`, alur kustomisasi gaya pribadi `MY-STYLES.md` (`~/lemo-my-styles/`), library sparse di `~/lemo-opuscar`, `scripts/setup.sh`, & CLI `scripts/lemo_helper.py`.
   - `earshot`: Mesin pembuat & pendengar efek suara (SFX/foley/ambience) CPU-only berbasis kode untuk agen AI (`Leonxlnx/earshot` v1.0, **100% MIT + CC0 Public Domain** aman komersial/SaaS): katalog **922 desain suara dalam 384 famili** (309 dipelajari dari 692 rekaman CC0), paket siap pakai `--set ui|game|arcade|film` + sprite howler.js (`webm,mp3`), `earshot build` + 99 resep cookbook, 252 film SFX bank (`sfx`/`kit`), `forge`/`fit`, listening/critique CPU (opsional `listen` CLAP+AST), 20 MCP tools (`earshot mcp`), sub-modul `modules/real-sound/` (33 file pipeline soundtrack rekaman nyata), & CLI `scripts/earshot_helper.py`.
2. **Interactive 3D / WebGL Graphics & Game Studio Suite**:
   - `pixelfx`: Pustaka 244 efek VFX & animasi pixel-art prosedural tanpa gambar (`patch-gg/pixelfx` v0.3.1, MIT, library zero-dependency di `~/pixelfx`): dual buffer `color` + `light` aditif, acting kerangka 3D 12fps dengan hitstop/shake/push (`createAct`), ekspor sprite sheet PNG + JSON format Aseprite (`tools/render.mjs --sheet`) untuk Phaser/PixiJS/Three.js/Godot/Unity, serta loop draft-render-look-refine (`tools/new.mjs`, `tools/check.mjs`).
   - `diorama`: Playbook & code kit Three.js diorama miniatur interaktif (`@sloemo/diorama` v5.7.0, MIT): 3 preset visual (`pixel` 64-warna dither + ink contour, `stroked-toon`, `pixel-stroke`), 3 mode sourcing aset berlisensi komersial (`SOURCES.md` + `CREDITS.md`), mode narasi & edukasi dengan inspeksi part reversibel, animasi murni `f(t)`, serta 8 skrip QA Playwright (`shoot.mjs`, `audit.mjs`, `frames.mjs`, `strip.mjs`, `sweep.mjs`, `portrait.mjs`, `probe.py`, `tile.py`).
   - `ohmygame-studio`: Integrasi AI Game Studio via MCP `ohmygame-studio` (generasi aset 2D/3D/rig/audio via provider pengguna, validasi Design & Asset Canvas `canvas_check`, web game Phaser/Three.js/R3F, multiplayer rooms/saves/leaderboards, playable interactive story nodes, plugin SDK Godot/Unity/Unreal/Blender/Aseprite/Tiled, dan playtest otomatis `game_use`).
   - `3d-configurator-simulator`: WebGL 3D Configurator & Biomechanical Prosthesis Simulator (Three.js, DracoLoader, Kinematics, HTML HUD).
   - `teardown`: Simulator 3D mesin & mekanikal interaktif offline single-page HTML, exploded view / cutaways, kinematic linkages, live telemetry HUD panels, dan 60fps video capture via Playwright & Three.js.
   - `threejs-fundamentals`, `threejs-geometry`, `threejs-materials`, `threejs-lighting`, `threejs-textures`, `threejs-animation`, `threejs-loaders`, `threejs-shaders`, `threejs-postprocessing`, `threejs-interaction`: 10 modul modular rekayasa WebGL Three.js.
3. **Machine Learning, Vision & Data**:
   - `ml-vision`: Clustering (K-Means, DBSCAN), Classification (LightGBM, XGBoost), PyTorch, YOLOv8/v11, ONNX INT8 quantization, FastAPI backend, dan in-browser WebGPU.
   - `comfyui`: Engine graf node modular AI media (`Comfy-Org/ComfyUI` v0.46.0, lisensi core GPL-3.0 terpisah) untuk generasi & edit gambar/video/audio/3D/vision (Flux, Qwen Image, Wan 2.1/2.2, LTX-Video, HunyuanVideo, ACE-Step, Hunyuan3D, SAM 3), otomasi HTTP/WebSocket API (`:8188`), `extra_model_paths.yaml`, mode `--offline`/`--disable-partner-nodes`, serta helper CLI zero-dependency `scripts/comfyui_helper.py` (probe server, validasi API vs UI JSON, ekstraksi workflow PNG).
   - `edge0`: Framework inferensi streaming MoE lokal open-source (`Edge0-AI/Edge0` v0.3.2, kode Apache-2.0 + `edge0-strata` MIT, lisensi model Edge0/Qwen Community terpisah) untuk `Edge0-145B`/`120B`/`35B` via `edge0-infer`, SSD expert offload (`--mmap-experts`, `--resident-budget-gib`), dual-GPU `--peer-device`, OpenAI/Anthropic local server (`localhost:8000/v1`), serta helper CLI zero-dependency `scripts/edge0_client_check.py`.
   - `audio8-tts`: Model TTS & zero-shot voice cloning ringkas dari `Edge0-AI/Audio8_TTS` (`0.6B Realistic Air` 23 bahasa incl. Indonesia & Melayu berlisensi Apache-2.0 via CUDA/SGLang Omni `:8010`/native `llama.cpp` GGUF `:8080`, serta `0.1B` CPU ONNX INT8 `:8024` Windows/Linux berlisensi Audio8 Community License v1.0 < US\$2M/tahun), lengkap dengan helper CLI `scripts/audio8_helper.py` (chunk <=150 karakter ke JSONL, cek WAV referensi, pemilih runtime/lisensi, probe server).
   - `voxcpm`: Model TTS multibahasa bebas-tokenizer **VoxCPM2** (`OpenBMB/VoxCPM`, 2B parameter, 48kHz audio studio, 30 bahasa incl. Indonesia/Melayu + 9 dialek Tiongkok, bobot & kode 100% Apache-2.0): **Voice Design** dari deskripsi teks tanpa audio referensi, **Controllable Cloning** (`--reference-audio` + `--control`), **Ultimate Cloning** (`--prompt-audio` + transkrip), word/char timestamps (`voxcpm[timestamps]`), LoRA/SFT fine-tuning (5-10 menit audio), serving `vLLM-Omni` (`/v1/audio/speech`), `Nano-vLLM`, & on-device GGUF `llama.cpp-omni`, dilengkapi helper CLI zero-dependency `scripts/voxcpm_helper.py`.
4. **Art Direction & Design Intelligence**:
   - `logo-design`: Desain identitas merek & logo SVG profesional (`kaankiziltug/logo-design-skill`, Lite MIT + galeri penuh 1.432 SVG di `~/logo-design-skill`): brief & word mapping, 8 tipe mark, konstruksi SVG geometris & koreksi optis, checkpoint konsep greyscale, serta 9 skrip Python zero-dependency (`svg_audit.py`, `concept_sheet.py`, `preview_sheet.py`, `presentation_board.py`, `render_png.py`, `export_variants.py`, `search_library.py`).
   - `posewear`: Galeri referensi visual 12 koleksi & komposer brief gambar (`v1.3.2`, kode MIT): pose + depth-pose berpasangan, pakaian, kostum anime/sejarah, potret, ekspresi, gaya rambut, latar, pencahayaan, properti, dan furnitur via MCP server `posewear_*` (`C:\Users\ASUS\posewear\mcp\server.mjs`) serta local workbench ComfyUI/`stable-diffusion.cpp` (`http://127.0.0.1:8787/`).
   - `design-dna`: Ekstraksi 3 dimensi desain (tokens, style, visual effects).
   - `paint`: Art direction visual universe, design system, dan audit desain.
   - `cast`: Genjutsu creative coding untuk motion, micro-interactions, dan wow-factor.
   - `motion-design-skill`: Prinsip animasi gerak UI, timing curves, dan koreografi.
   - `_jutsu`: 15 sub-keahlian kreatif modular (canvas-generative, compose-motion, swiftui-motion, threejs-r3f, gsap, css-native).
5. **Anti-Slop Filter & Delivery Gate Suite**:
   - `unslop`: Redline UI makeover 9-pass karya Damir Sokolovsky (`@heydamir`, CC BY 4.0) untuk memoles layar AI/vibecoded menjadi antarmuka berkarakter produk (audit Heavy/Light/No Slop, arah 5-baris, urutan Spacing -> Color -> Icons -> Copy -> Type -> Layout -> Details -> Visuals -> Motion, aturan RTL Arab/Ibrani, `scripts/snapshot.mjs` untuk snapshot situs live via URL, serta `scripts/story.mjs` untuk merender video morphing redline <10 detik; melengkapi filter `antislop`).
   - `antislop`: Core filter dengan 38 aturan mutlak (R-01..R-38), Liveliness Toolkit (dials ENERGY/RHYTHM/MOTION), dan Mandatory Delivery Gate.
   - `antislop-ui`: Filter visual, Purpose-Gate R-01..R-22, dose caps glow/glassmorphism, eliminasi bento grid seragam.
   - `antislop-copywriting`: Filter copywriting, eliminasi buzzwords AI, larangan mutlak em dash `—` (R-02), CTA spesifik.
   - `antislop-human`: Aksesibilitas WCAG AA, skrip pemeriksa kontras matematis `contrast-check.py`, keyboard navigation.
   - `antislop-layoutmobile`: Layout responsif ponsel, eliminasi kebocoran overflow horizontal (R-03), tap target $\ge$ 44px.
   - `antislop-code`: Higienitas komentar kode, penghapusan komentar AI redundan.
6. **Core Software Engineering, Architecture, Reporting & Verification**:
   - `backend`, `frontend`, `pm`, `qa`, `playwright`, `playwright-skill`, `graphify`, `goal-tracker`, `tech-critic`, `agentic-ai`.
   - `database-architect`: Arsitektur database modern, akurasi data ACID, & optimasi `GET` relasional lintas engine (PostgreSQL 17/18 + Supabase, MySQL 8.4 LTS / MariaDB, SQLite WAL, & ORM Eloquent/Prisma/Drizzle/SQLAlchemy; distilasi netral `supabase/agent-skills` + `planetscale/database-skills` MIT + standar hub): anti-N+1 & anti-Cartesian, `LATERAL JOIN`, Keyset pagination, Covering/Partial/Functional Indexes, UUIDv7, Views, Materialized Views, Stored Procedures, Triggers, RLS initPlan, **Internet Research-First Protocol**, & auditor SQL lokal `scripts/sql_audit.py`.
   - `supabase`: Ekosistem platform & **Storage Buckets Supabase** (`supabase/agent-skills` MIT v0.1.2 + ekstensi hub): isolasi Private vs Public Bucket untuk dokumen & gambar, Signed URLs & Signed Upload URLs, kebijakan RLS `storage.objects` & folder scoping (`storage.foldername`), aturan upsert `INSERT+SELECT+UPDATE`, TUS resumable upload (>6 MB), protokol S3, on-the-fly Image Transformations, orphan cleanup, Auth/`@supabase/ssr` (`getClaims` Asymmetric JWT vs `getUser`), Edge Functions, Realtime, `pg_cron`/`pgmq`, IPv4 pooler `6543`, Keep-Alive CronJob, CLI/MCP, live `changelog.md`, & auditor lokal `scripts/supabase_audit.py`.
   - `defensive-security-review`: Metodologi audit keamanan kode defensif & manajemen kerentanan internal (pendamping role `security-engineer` & `rules/40-security-rbac.md`): penelusuran *trust boundary* berbasis hipotesis, 7-Point Defensive Triage Gate anti-false-positive, pola remediasi aman multi-stack, serta helper Python zero-dependency `scripts/redact_audit_log.py` untuk mendeteksi dan menyensor secret/PII pada laporan audit.
   - `habblaud`: Kantor virtual pixel-art lokal (`http://localhost:4747`, Node 22.12+ zero runtime deps / Docker) untuk memantau sesi Claude Code & Codex secara real-time via SSE (ruangan per proyek, subagen, timer shell latar belakang, kuota 5 jam/mingguan, event PR/CI GitHub, Day Timelapse, My Day analytics, live terminal & plugin izin/pesan lokal; aplikasi standalone di `~/habblaud`).
   - `clipy`: Perekam layar AI-native & pembaca konteks video ke Markdown **AREC v1.4** (`clipy-recorder/clipy`, Apache-2.0, `@clipy/cli`): menonton YouTube/Loom/video lokal (`clipy context import`), merekam layar/mikrofon atau halaman headless (`clipy record --local`, `clipy session start/stop`) lengkap dengan transkrip on-device, momen kunci & screenshot FFmpeg, plus helper CLI `scripts/arec_inspect.py`.
   - `webbrain`: Delegasi tugas ke sesi browser Chrome/Edge nyata yang sudah login (cookies, SSO, MFA aktif) via ekstensi WebBrain & `@webbrain/mcp-server` (`webbrain_run`, `webbrain_extract` JSON Schema, HMAC pairing port `17374`, `/watch`, `/workflow`, `/teach`, Vision mode; melengkapi `playwright` yang khusus E2E test terisolasi).
   - `stack-diagram`: Diagram arsitektur cloud, monorepo, dan service topology engineering-drawing dengan logo resmi (AWS, GCP, Azure, K8s, svgl, devicon), orthogonal routing bebas tabrakan label, serta output multi-format (self-contained HTML offline, PNG light/dark, dan TSX React).
   - `archify`: Diagram interaktif mandiri (*standalone HTML*) dan One-Page Explainer (10 tipe: architecture, workflow, sequence, dataflow, lifecycle/state, ERD, class, tree, timeline, waterfall), penelusuran path tracing, visual inspection, dark/light theme, ekspor image/SVG/WebM, dan verifikasi automated gate CLI (`node bin/archify.mjs finalize`).
   - `excel-export`: Pipeline ekspor data tabular performa tinggi (FastExcel / FastXlsxWriter streaming vs PhpSpreadsheet, auto column sizing, number formatting, anti-OOM).

---

## 5. Mandatory Delivery Gate Protocol (PASS/FAIL Report)

Sebelum deliverable diserahkan kepada pengguna, agen wajib memvalidasi ketiadaan cacat AI generik melalui laporan 4-blok:
- **Block 1: Hard Gate (Mutlak)**: Bebas em dash `—` (R-02), bebas overflow mobile (R-03), data & statistik riil tanpa rekayasa (R-17), tanpa testimoni fiktif (R-18), tanpa tombol/link mati (R-26), kontras rasio WCAG AA $\ge$ 4.5:1 / 3:1 (R-25), navigasi keyboard Tab/Enter/Escape (R-32), dan verifikasi click-through smoke test (R-35).
- **Block 2: Purpose-Gate**: Seluruh teknik visual (gradient, glow, shadow, glassmorphism, background pattern, animasi) memiliki alasan fungsi/hierarki tertulis 1 kalimat (R-31) dan mematuhi batasan dosis (*dose caps*).
- **Block 3: Liveliness**: Menetapkan dial eksplisit (ENERGY 1-3, RHYTHM 1-3, MOTION 1-3) dan memastikan komposisi bervariasi sesuai identitas brand.
- **Block 4: Craftsmanship (C-1 s.d C-5)**: Desain didorong oleh kebutuhan konten riil (*content-driven composition*), berdaya tahan di semua state (*empty, loading, error*), dan bebas dari kloningan produk populer tanpa instruksi eksplisit.

---

## 6. Basis Pengetahuan Enterprise: Rules, Workflows & Production Case-Bank

Seluruh agen wajib mengintegrasikan standar enterprise yang terakumulasi di `rules/`, `workflows/`, dan `knowledge/`:

1. **Enterprise Guardrails & Rules (`rules/` & `.agents/rules/`)**:
   - `00-core-guardrails.md`: Aturan mutlak kepatuhan skema, error logging, sanitasi input, isolasi kredensial, Zero-Direct-CRUD phpMyAdmin, proteksi commit rekan tim (*Co-Developer Guard*), timezone dinamis, bahasa DB English vs UI Indonesia, dan Audit Skenario Celah Lapangan.
   - `01-workflow-discipline.md`: Siklus OODA, Review Gate (rincian tabel terdampak INSERT, Data Engine Strategy, Analogi Bisnis), eliminasi dead code sisa iterasi, higienitas komentar kode bebas meta-jargon AI, dan label UI human-friendly.
   - `10-architecture.md` & `11-structure-routing.md`: Arsitektur 4-layer (Controller -> Service -> Repository -> Model), Zero Inline FQCN (`use` import header), modular route partials (`routes/partials/[resource].php`), dan transactional safety.
   - `20-database.md` & `21-database-reasoning.md`: Standar konvensi tabel, migrasi statis `Schema::create` sesuai dump SQL terbaru, pemetaan evolusi skema Legacy vs Modern, serta tata kelola Stored Procedures & Database Views.
   - `30-ui-frontend.md`: Single Title header index tanpa breadcrumb, breadcrumb form bergaris bawah, anti-clipping modal datepicker, DRY reusable dual-mode partial modals, seamless pill input groups, toast feedback & instant toggle switch.
   - `30-ui-component-reasoning.md`: Matriks reasoning elemen UI (Toast vs Modal vs Drawer vs Popover), Z-index layering, dan auto-dismiss timers.
   - `31-ui-reports.md`: Single Unified Table (zero double-scroll DataTables), Pure Numeric Typography (tanpa "Rp "), pewarnaan semantik data finansial, plain icon detail, dan standar tombol Excel Pill (`.dt-buttons .buttons-excel`).
   - `32-visual-first-engineering.md`: Protokol Visual Planning Gate (ASCII wireframe), Visual Anchor (scratch/ui-references/), dan 4 Invarian Visual Craftsmanship.
   - `40-security-rbac.md`: RBAC granular, Spatie permissions, proteksi IDOR, dan sanitasi payload mutasi.
   - `50-report-export.md`: Pedoman ekspor laporan skala besar (FastXlsxWriter chunking, cursor pagination, batch memory flushing, dan tombol ekspor pill standar).
2. **Standard Operating Workflows (`workflows/` & `.agents/workflows/`)**:
   - `task-review-protocol.md`: 7 Pilar Evaluasi sebelum pengembangan (Data Engine Strategy, Tabel Terdampak INSERT, Analogi Nyata, Audit Skenario Celah Lapangan, Konsultasi SP/View, Visual Planning Gate, dan Rollback Plan).
   - `new-module.md`: Siklus hidup pembuatan modul enterprise (Migration -> Model -> Repo -> Service -> Controller -> Modular Route Partials -> Views -> E2E Test).
   - `new-prd-feature.md`: Siklus hidup pembuatan fitur berbasis PRD (PRD -> DB Schema -> Shared Contract -> API -> Store -> UI -> QA -> Delivery Gate).
   - `new-report.md`: Standar implementasi laporan tabular/finansial (Filter bar -> Fast query -> DataTables DOM -> Streaming export).
   - `add-db-column.md`: Modifikasi skema basis data produksi aman tanpa downtime (*backward compatible*).
   - `fix-403.md`: Root cause analysis dan resolusi izin/akses ditolak (RBAC/Policy audit).
   - `multi-device-collaboration.md`: Protokol kolaborasi multi-perangkat (`git pull --rebase origin main`, linear history, zero conflict).
   - `playwright-testing.md`: Pengujian visual & interaksi E2E otomatis sebelum rilis ke staging/production.
   - `add-new-skill.md`: SOP penambahan skill baru (inspeksi aman anti-hang, audit Zero-Overlap & Hybrid, pendaftaran preset `scaffold-spoke.js`, sinkronisasi 3-arah, dan validasi otomatis `test:system`).
3. **Enterprise Case-Bank (`04-case-bank/cases/` & `knowledge/bug-cases.md`)**:
   - **35 Kasus Produksi Terverifikasi** (`04-case-bank/`) dengan Dual-Approval Gate (`qa-engineer` & `tech-critic`) serta **46 Kasus Bug Tervalidasi** (`Kasus #01` s.d `Kasus #47` di `knowledge/bug-cases.md`).
   - Mencakup preseden arsitektur: produksi video berbasis kode & kit aset `motlab`/`motlab-assets`, diagram alur interaktif Archify, topologi cloud stack-diagram, financial ledger driver withdrawal, Web3 SSR hydration mismatch, video shorts millisecond retention, production SQL schema sync, real-time ETD state-machine guard, JsonResource resolve, MySQL Error 1364, Select2 optgroup CSS isolation, stacked profile UI & `validateWithBag`, dan reactive studio customization.
4. **Knowledge Blueprints & Hub-and-Spoke Protocol (`knowledge/` & `.agents/knowledge/`)**:
   - `team-alignment-framework.md`: Pola komunikasi 3 Kalimat Emas ke stakeholder, Contract-First JSON protocol untuk API eksternal, Pre-Development Sanity Gate, dan Kamus Zero-Jargon.
   - `financial-ledger-transactions.md`: Blueprint pemisahan tabel request vs disbursement penarikan insentif supir dengan atomic locking dan `width_code`.
   - `web3-client-architecture.md`: Blueprint Pure Client-Side Web3 Terminal, eliminasi Next.js SSR hydration mismatch, dan resilient RPC fallback pool.
   - `video-retention-engineering.md`: Blueprint video shorts viral (The 3-Second Hook, pacing, timeline sub-detik milidetik, audio waveform snapping).
   - `production-db-sync.md`: SOP sanitasi, reset auto-increment sequence, dan mitigasi schema drift saat mengimpor dump SQL produksi.
   - `hub-and-spoke-sync.md`: Protokol Master Hub (`agentic AI`) vs Child Spokes (`E-Comerce-BucketFlowers`, `adminShuttleV3`, dll).
   - `spoke-adoption-guide.md`: Protokol adopsi, 3 peran penyelaras (`domain-retriever`, `policy-schema-enforcer`, `goal-tracker`), 2 pertanyaan kustomisasi onboarding (Git auto-push & database/storage), serta 4 alur operasional wajib untuk proyek anak.
   - `stored-procedures-and-views.md`: Blueprint arsitektur Stored Procedures & Database Views untuk MySQL (`adminShuttleV3`) dan PostgreSQL/Supabase (RPC & Views), mitigasi SQL injection, konteks DEFINER vs INVOKER, dan protokol konsultasi optimasi.
   - `payment-logistics-integrations.md`: Blueprint integrasi payment gateway Midtrans/QRIS dan agregator logistik Biteship.
   - `upstream-repos-registry.md`: Daftar induk permanen seluruh 42 repo GitHub/open-source upstream (URL resmi, lisensi, lokasi clone `~/` vs `skills/`, dan perintah clone/install penuh on-demand).
   - `saas-agentic-office-blueprint.md`: Master Blueprint SaaS *Agentic Office OS* (kantor virtual 3D 4 zona + 24 karakter manusia halus Swappable Skin Style 1 VRoid/.vrm <-> Style 2 Semi-Realistis/.glb + Mixamo MoCap Rp 0, Mission Control OODA, Asset Forge, skema DB/Storage Supabase, & roadmap MVP).
   - `skill-modernization-tracker.md`: Backlog lintas gelombang modernisasi skill berprotokol Internet Research-First (Wave 1 Database + Supabase selesai; Wave 2-5 terjadwal bertahap).
5. **Scaffolding Stubs & Autonomous Spoke Scaffolder (`.agents/stubs/`, `05-spoke-template/` & `scripts/`)**:
   - `stubs/`: Template boilerplate arsitektur 4-layer (`controller.stub`, `service.stub`, `repository.stub`) untuk standarisasi pembuatan modul baru.
   - `05-spoke-template/` & `scripts/scaffold-spoke.js`: Mesin scaffolding otomatis starter pack `.agents` anak (`npm run spoke:scaffold`).
   - `.agents/README.md`: Peta navigasi aturan lokal berbasis area tugas (Backend, Routing, DB, UI Form, Reports, RBAC, Export).
   - `01-roles/EXPERT_PERSONAS_DNA.md`: 16 Karakteristik Ahli (Mental Models) pemandu penalaran multi-agen.
