# Master Blueprint: Agentic Office OS (SaaS Virtual Office, Mission Control & Asset Simulator)

> **Status**: Planning Blueprint v1.0 (Locked Visual Direction: **Style 1 - Stylized Modern / Anime Halus** dengan arsitektur **Swappable Skin** siap tukar ke **Style 2 - Semi-Realistis ala The Sims / Cyberpunk Office** tanpa ubah kode inti).
> **Fondasi Hub**: 24 Peran 4-Tier (`01-roles/`), 82 Skill Modular (`skills/`), OODA Loop, Separation of Duty (No Self-Review), Circuit Breaker 3x, Case-Bank, `database-architect` (#81), `supabase` (#82), dan `knowledge/upstream-repos-registry.md`.

---

## 1. Visi Produk & Diferensiasi SaaS

**Agentic Office OS** adalah platform SaaS *Multi-Agent Software, Content & Asset Studio* tempat pengguna bertindak sebagai **Founder / Creative Director** yang memimpin sebuah kantor digital berisi **24 agen AI spesialis berkarakter manusia halus**, bukan sekadar kotak chat teks biasa.

### 3 Mode Tampilan Terpadu (*Hybrid Dual-View + Asset Forge*)
1. **Mode 1 - Living Office 3D (`[Office 3D]`)**:
   - Kantor futuristik 3D interaktif yang bisa di-orbit/zoom/klik per ruangan dan per karakter.
   - Setiap agen memiliki nama, meja kerja, ekspresi wajah, dan animasi *motion capture* manusia asli (duduk mengetik, berpikir, berjalan membawa paket *handoff* dari meja Builder ke meja Reviewer, hingga mengangkat indikator `!` saat butuh persetujuan manusia di Escalation Gate).
2. **Mode 2 - Futuristic Mission Control (`[Mission Control]`)**:
   - Tampilan telemetri *single-pane-of-glass* berdensitas tinggi: graf siklus OODA (`Observe -> Orient -> Decide -> Act`), live terminal/diff preview, meteran biaya token & kuota, serta antrean kartu persetujuan (*Human-in-the-Loop Approval Queue*).
3. **Mode 3 - Asset & Office Simulator Forge (`[Asset Forge]`)**:
   - Pengguna dapat mengkustomisasi ruangan kantor (*drag-and-drop* meja hologram, server rack, layar telemetry), mengedit karakter & loadout skill agen (seperti *The Sims* / *Game Dev Tycoon*), serta menciptakan aset nyata (sprite VFX via `pixelfx`, diorama 3D via `diorama`, video promo via `motlab`/`brief2mp4`, logo SVG via `logo-design`).

---

## 2. Arsitektur Swappable Character Skin (Style 1 <-> Style 2 Tanpa Rewrite)

Agar Anda dapat menguji **Style 1 (Stylized Modern / Anime Halus)** terlebih dahulu dan bebas berpindah ke **Style 2 (Semi-Realistis ala The Sims / Cyberpunk Office)** kapan saja tanpa membongkar kode kantor, seluruh karakter wajib berjalan di atas 1 kontrak **Adapter Pattern** (`AgentAvatarAdapter`):

```text
[OODA Event Stream (Supabase Realtime)]
                 |
                 v
   [Agent State Machine + A* Pathfinding]
   (IDLE | THINKING | WORKING | WALKING_HANDOFF | REVIEWING | WAITING_APPROVAL | CELEBRATING | BLOCKED)
                 |
                 v
      [AgentAvatarAdapter Interface]
        /                        \
       v                          v
[Pack A: Style 1 (MVP)]    [Pack B: Style 2 (Swap Ready)]
VRoid Studio (.vrm)        Blender MPFB2 / TRELLIS / Hunyuan3D (.glb + Draco)
+ @pixiv/three-vrm         + Three.js GLTFLoader + DRACOLoader
+ Spring Bones & Face      + PBR Skin / Cyberpunk Office Outfits
        \                        /
         v                      v
  [1 Paket Shared Motion Capture Animations (Adobe Mixamo - GRATIS)]
  (sitting_typing, idle_stand, walking, thinking, talking, hand_raise, celebrate)
```

### Aturan Checkpoint Hemat Waktu (Wajib di Fase 1)
- **Jangan buat 24 karakter sekaligus di awal!**
- Buat dan uji **4 Karakter Perwakilan (*Hero Squad*)** saja dulu (1 per zona ruangan: **Aria**, **Raka**, **Bima**, **Arga**) dalam **Style 1 (`.vrm`)** di kantor 3D hidup.
- **Visual Evaluation Gate**: Setelah Anda cek langsung di browser (pencahayaan, proporsi tubuh, keluwesan gerakan mengetik & berjalan), putuskan:
  - **Cocok** -> lanjutkan pembuatan 20 karakter lainnya dengan Style 1.
  - **Ingin ubah** -> ganti paket avatar ke **Style 2 (`.glb` semi-realistis)** cukup dengan mengganti manifest `skin_pack: "glb_semireal"` tanpa mengubah logika game, database, atau HUD.

---

## 3. Pemetaan Lengkap 24 Karakter Bernama & 4 Zona Kantor

Seluruh **24 peran resmi** di `01-roles/` dipetakan 1-ke-1 ke 4 zona ruangan kantor (nama karakter default dapat diubah bebas oleh pengguna di workspace masing-masing):

### Zona 1: Command Lobby (Orchestration Tier - 5 Karakter)
| # | Role ID (`01-roles/orchestration/`) | Nama Default | Posisi & Aktivitas Visual di Kantor | Skill Utama |
| :-: | :--- | :--- | :--- | :--- |
| 1 | `triage-router` | **Aria** | Resepsionis Komando / Reception Hologram; menyambut brief user & mengarahkan tim | `agentic-ai` |
| 2 | `problem-decomposer` | **Reno** | Papan Kanban Kaca; memecah brief menjadi kartu sub-tugas & dependensi | `agentic-ai`, `pm` |
| 3 | `goal-tracker` | **Sora** | Konsol Single Source of Truth; mengunci constraint & melacak progres milestone | `goal-tracker` |
| 4 | `context-state-pruner` | **Niko** | Arsip Memori; merapikan log panjang agar token tetap hemat | `agentic-ai` |
| 5 | `synthesis-voice` | **Maya** | Meja Presentasi Klien; merangkum hasil multi-agen menjadi laporan akhir | `antislop-copywriting` |

### Zona 2: Build Lab & Asset Forge (Builders Tier - 9 Karakter)
| # | Role ID (`01-roles/builders/`) | Nama Default | Posisi & Aktivitas Visual di Kantor | Skill Utama |
| :-: | :--- | :--- | :--- | :--- |
| 6 | `backend-engineer` | **Raka** | Workstation Server & DB; membangun API, migrasi SQL, Storage Buckets, & RLS | `backend`, `database-architect`, `supabase`, `excel-export` |
| 7 | `frontend-engineer` | **Nadia** | Dual-Monitor UI Studio; membangun Next.js/Vue/Nuxt & Three.js WebGL | `frontend`, `shadcn-ui`, `untitled-ui`, `3d-configurator-simulator`, `threejs-*` |
| 8 | `ui-ux-designer` | **Lina** | Meja Art Direction & Wireframe; menyusun sistem visual, logo, & polish anti-slop | `paint`, `cast`, `design-dna`, `unslop`, `logo-design`, `motion` |
| 9 | `multimedia-video-engineer` | **Kira** | Ruang Editing & Timeline Studio; membuat video promo, anime, TTS, & short-form | `motlab`, `brief2mp4`, `remocn`, `ffmpeg-skill`, `hyperframes`, `voxcpm`, `rea-video`, `make-an-anime` |
| 10 | `ml-vision-engineer` | **Zaki** | Lab AI & Computer Vision; melatih/mengoptimasi model YOLO, ONNX, & WebGPU | `ml-vision`, `comfyui`, `edge0` |
| 11 | `web3-blockchain-architect` | **Vero** | Terminal Kripto Terisolasi; menyusun Solana Web3/Anchor & RPC resilient | `frontend`, `defensive-security-review` |
| 12 | `ai-engineer` | **Dito** | Bengkel Prompt, MCP & Asset Tooling; merancang skema JSON, agent tools, & game asset pipeline | `ohmygame-studio`, `pixelfx`, `diorama`, `posewear`, `teardown` |
| 13 | `domain-retriever` | **Milo** | Perpustakaan Knowledge Graph; memetakan struktur codebase & arsitektur | `graphify`, `archify`, `stack-diagram` |
| 14 | `copywriter` | **Tasha** | Sudut Editorial; menulis copy produk, CTA, dan konten sosial bebas jargon AI | `antislop-copywriting`, `instagram-agent` |

### Zona 3: QA, Audit & Strategy Wing (Reviewers Tier - 7 Karakter, *No Self-Review*)
| # | Role ID (`01-roles/reviewers/`) | Nama Default | Posisi & Aktivitas Visual di Kantor | Skill Utama |
| :-: | :--- | :--- | :--- | :--- |
| 15 | `qa-engineer` | **Bima** | Ruang Simulasi Browser; menjalankan Playwright E2E, uji edge-case & concurrency | `qa`, `playwright`, `playwright-skill`, `webbrain`, `clipy` |
| 16 | `security-engineer` | **Tania** | Security Vault; audit OWASP, RLS/Storage audit, & redaksi PII/secret | `defensive-security-review`, `supabase` (`supabase_audit.py`) |
| 17 | `tech-critic` | **Arga** | Meja Devil's Advocate; menguji asumsi, fallacy, halusinasi, & veto kualitas | `tech-critic`, `antislop` |
| 18 | `product-manager` | **Dian** | Ruang PRD & Roadmap; menjaga kesesuaian fitur terhadap target bisnis | `pm` |
| 19 | `business-sales-manager` | **Fajar** | Konsol Monetisasi & Funnel; mengevaluasi pricing, ROI, & strategi komersial | `pm`, `instagram-agent` |
| 20 | `user-test-professional` | **Celine** | Lab Aksesibilitas; cek WCAG AA, kontras warna, mobile layout, & heuristik UX | `antislop-human`, `antislop-layoutmobile` |
| 21 | `data-cross-verifier` | **Bagas** | Meja Audit Data; verifikasi akurasi angka, agregasi SQL, & bebas data fiktif | `database-architect` (`sql_audit.py`) |

### Zona 4: Glass Boardroom (Governance Tier - 3 Karakter)
| # | Role ID (`01-roles/governance/`) | Nama Default | Posisi & Aktivitas Visual di Kantor | Peran Pengaman Sistem |
| :-: | :--- | :--- | :--- | :--- |
| 22 | `policy-schema-enforcer` | **Klara** | Gerbang Delivery Gate; cek kontrak skema JSON/YAML & 4-Block Delivery Gate | Validasi output sebelum diserahkan ke user |
| 23 | `deadlock-fallback-resolver` | **Gema** | Panel Circuit Breaker; menghentikan loop revisi >= 3x secara otomatis | Anti-burn token & pemutus loop |
| 24 | `escalation-gate` | **Rama** | Meja Persetujuan Founder; menyalakan lampu `!` & meminta konfirmasi Human-in-the-Loop | Pengaman aksi destruktif / deploy / pembayaran |

---

## 4. Pipeline Pembuatan Aset Halus Rp 0 ($0) dengan Gemini Pro

*(Catatan 2026: **Ready Player Me** resmi tutup per 31 Jan 2026 setelah diakuisisi Netflix, sehingga tidak dipakai dalam arsitektur ini.)*

### A. Pipeline Karakter Style 1 (Primary MVP - Stylized Modern / Anime Halus)
1. **Konsep Visual (Gemini Pro - Rp 0)**: Generate lembar referensi wajah, gaya rambut, palet warna seragam/jaket modern-futuristik per divisi (Lobby = Cyan/Slate, Build Lab = Amber/Graphite, QA Vault = Emerald/Obsidian, Boardroom = Pearl/Cobalt).
2. **Pembuatan Mesh & Rigging Otomatis (`VRoid Studio` Windows - 100% Gratis)**:
   - Buat karakter manusia halus lengkap dengan rambut berfisika (*spring bones*), jari tangan penuh, dan *blendshapes* ekspresi wajah (fokus, senyum, kaget, berpikir).
   - Ekspor format **`.vrm`** (VRM 1.0).
3. **Animasi Manusia Halus (`Adobe Mixamo` - 100% Gratis)**:
   - Unduh 1 paket klip MoCap manusia asli (`Idle`, `Sitting Typing`, `Walking`, `Thinking`, `Talking`, `Raising Hand`, `Cheering`) dalam format FBX/GLB, lalu retarget sekali saja ke format `.vrma` / Three.js `AnimationClip` yang dibagikan ke seluruh 24 karakter.
4. **Optimasi WebGL**: Kompres tekstur menjadi WebP/KTX2 (`gltf-transform`) agar setiap karakter berukuran **1.5-3.5 MB** dan mulus 60fps di browser.

### B. Pipeline Properti Kantor Futuristik & Opsi Swap Style 2 (Rp 0)
1. **Properti Kantor Futuristik** (meja kaca hologram, kursi ergonomis, server rack LED, monitor melayang, ruang rapat kaca, tanaman):
   - Konsep di **Gemini Pro** -> ubah ke 3D `.glb` memakai **Microsoft TRELLIS** / **Tencent Hunyuan3D** (open-source gratis via Hugging Face Spaces / ComfyUI lokal) atau pemodelan bersih di **Blender** (gratis) -> kompres dengan **Draco** (`DRACOLoader`).
2. **Opsi Swap ke Style 2 (Semi-Realistis ala The Sims / Cyberpunk Office)**:
   - Buat base humanoid semi-realistis gratis di **Blender + add-on MPFB2 (MakeHuman, 100% CC0 komersial)** atau **Gemini Pro (A-Pose) -> TRELLIS/Hunyuan3D -> Adobe Mixamo / Reallusion AccuRIG** -> ekspor `.glb` terkompresi Draco -> pasang ke paket `glb_semireal`.

### C. Anggaran Kinerja WebGL (Wajib Anti-Lag di Laptop & Mobile)
- Batasi `renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2))`.
- Target poligon: **12k-25k triangles per karakter**; gunakan `InstancedMesh` untuk properti kantor berulang (kursi, meja, lampu, tile lantai).
- **Active Roster Culling**: Saat default, tampilkan 6-8 karakter yang sedang aktif bekerja di meja (karakter lain *standby* atau di-load malas / *lazy-loaded* saat dipanggil), dan wajib panggil `.dispose()` pada geometry/material/texture saat mengganti skin atau ruangan.

---

## 5. Tata Letak Antarmuka (ASCII Wireframe - Rule 32 Visual-First)

```text
+---------------------------------------------------------------------------------------------------+
| [AGENTIC OFFICE OS] | Workspace: TokoSaaS v1 | [Office 3D] [Mission] [Asset Forge] | Skin:[Style1]|
| OODA: ACT (3/5)     | Active: 4 Agents       | Cost: $0.18 (BYOK)  | [!] 1 Approval | [Profile]   |
+-------------------------------------------------------------------+-------------------------------+
|                                                                   | AGENT INSPECTOR               |
|  [ZONA 1: COMMAND LOBBY]        [ZONA 4: GLASS BOARDROOM]         | Name   : Raka                 |
|   * Aria (Router) [Idle]         * Rama (Escalation) [!]          | Role   : backend-engineer     |
|   * Sora (Goal)   [Locked]       * Klara (Policy)    [Ready]      | State  : WORKING (Typing...)  |
|             |                                  ^                  | Skills : [database-architect] |
|             v  (animated walking handoff)      |                  |          [supabase]           |
|  [ZONA 2: BUILD LAB & FORGE]    [ZONA 3: QA & SECURITY VAULT]     +-------------------------------+
|   * Raka (Backend) [Typing] ---> * Bima (QA)     [Testing]        | LIVE OUTPUT / PREVIEW         |
|   * Nadia (UI)     [Coding]      * Tania (Sec)   [Auditing]       | [Stream] [Code/Diff] [Assets] |
|   * Kira (Video)   [Render]      * Arga (Critic) [Reviewing]      | > supabase_audit.py: 0 traps  |
|   * Dito (3D/Game) [Forge]                                        | > Handing off PR -> Bima (QA) |
|                                                                   +-------------------------------+
|  [Camera: Overview | Lobby | Build | QA | Boardroom] [Customize]  | COMMAND BAR                   |
|  [Hover/Click any character -> smooth camera focus + expression]  | "> Buat halaman upload KTP    |
|                                                                   |    pakai Private Bucket"      |
+-------------------------------------------------------------------+-------------------------------+
```

---

## 6. Arsitektur Teknis SaaS, Skema Supabase & Kepatuhan Lisensi

### Stack Inti (Hemat Infrastruktur, Siap Multi-Tenant)
- **Frontend**: Next.js App Router (TypeScript) + Tailwind CSS + React Three Fiber (`three`, `@react-three/fiber`, `@react-three/drei`, `@pixiv/three-vrm`) + Zustand + komponen aksesibel (`shadcn-ui` / `untitled-ui`).
- **Backend, Auth, Realtime & Storage**: **Supabase** (mengikuti standar Skill #81 `database-architect` & Skill #82 `supabase`):
  - **Auth (`@supabase/ssr`)**: `getClaims()` (Asymmetric JWT lokal) untuk proteksi route & workspace, `getUser()` untuk billing/mutasi sensitif, **dilarang** `getSession()` di server maupun otorisasi via `user_metadata`.
  - **Realtime Broadcast**: Menyiarkan posisi karakter, status animasi, dan event handoff antar meja secara real-time per channel workspace (terproteksi RLS).
  - **Queues (`pgmq`) + Worker Sandbox**: Eksekusi skill berat (FFmpeg, Python, build kode) dijalankan di container terisolasi (Docker / E2B / Modal / Fly Machines), bukan di proses web utama.
  - **BYOK (Bring Your Own Key)**: API key milik pengguna (Gemini Pro / OpenAI / Anthropic / Fal) dienkripsi **AES-256-GCM** di server sebelum disimpan.

### Skema Database Inti (PostgreSQL / Supabase)
| Tabel | Fungsi Utama | Guardrail Akurasi & Keamanan (`database-architect` + `supabase`) |
| :--- | :--- | :--- |
| `workspaces`, `workspace_members` | Multi-tenant organisasi & role (`owner`, `admin`, `member`) | Composite index `(workspace_id, user_id)`; RLS `(select auth.uid())` di semua tabel |
| `office_layouts` | Posisi ruangan, tema pencahayaan, & properti 3D yang dipasang user | JSONB tervalidasi skema + `version` untuk optimistic locking |
| `agent_roster_configs` | Kustomisasi 24 agen per workspace (nama kustom, `role_id`, `skin_pack`, `avatar_path`, `equipped_skills[]`, `desk_slot`) | Mendukung toggle instan `vrm_stylized` <-> `glb_semireal` |
| `ooda_runs`, `ooda_tasks` | Siklus eksekusi tugas, status FSM, `builder_role`, `reviewer_role`, `rework_iteration_count` | `CHECK (builder_role <> reviewer_role)` (No Self-Review di level DB!) & `CHECK (rework_iteration_count <= 3)` (Circuit Breaker!) |
| `handoff_events` | Log perpindahan tugas antar karakter (dipakai animasi jalan & audit trail) | Keyset pagination `(created_at, id)` untuk timeline cepat |
| `workspace_artifacts` | Metadata output agen (kode, PDF, gambar, video, 3D `.glb`) | Simpan `bucket_id`, `storage_path`, `mime_type`, `size_bytes`, `sha256` (bukan Signed URL expired!) |
| `user_provider_keys` | Kunci BYOK terenkripsi AES-256-GCM per workspace | Tidak pernah terekspos ke Data API publik; akses hanya via server/Edge Function |

### Konfigurasi Supabase Storage Buckets
| Bucket ID | Visibilitas | Isi | Aturan Keamanan |
| :--- | :---: | :--- | :--- |
| `public-avatar-packs` | Public | Paket avatar Style 1 (`.vrm`), Style 2 (`.glb`), & klip MoCap `.vrma` resmi platform | Read publik via Smart CDN; write hanya admin platform |
| `public-office-props` | Public | Katalog properti kantor 3D Draco `.glb` & thumbnail WebP | Read publik; write hanya admin; blokir raw `image/svg+xml` dari user |
| `private-workspace-artifacts` | **Private** | Output proyek tenant (dokumen, screenshot, video render, paket `.glb` kustom) | RLS `storage.objects` cek `(storage.foldername(name))[1]` = `workspace_id` anggota + `INSERT+SELECT+UPDATE` untuk upsert + `createSignedUrl(path, 120)` + hapus orphan via Storage API / `pgmq` |

### Matriks Kepatuhan Lisensi Komersial SaaS
Merujuk pada [upstream-repos-registry.md](./upstream-repos-registry.md):
- **Core SaaS (Aman Komersial dengan Atribusi)**: Skill berlisensi **MIT & Apache-2.0** (`database-architect`, `supabase`, `pixelfx`, `diorama`, `teardown`, `brief2mp4`, `ffmpeg-skill`, `hyperframes`, `voxcpm`, `ohmygame-studio`, `archify`, `stack-diagram`, `logo-design`, `instagram-agent`, `rea-video`, `make-an-anime`, `habblaud`).
- **Modul Terpisah / Optional BYO-Worker**:
  - **ComfyUI** (GPL-3.0): Jalankan hanya sebagai microservice container terpisah via HTTP/WS API (bukan di-link/bundle ke kode proprietary).
  - **Remotion** (`remocn`, `video-shotcraft`, `motion-video-production`): Memerlukan lisensi komersial Remotion tersendiri jika dioperasikan sebagai perusahaan/tim 4+ orang.
  - **MoCha** & **Audio8 0.1B**: Lisensi riset/community -> sediakan hanya untuk mode riset/non-komersial atau worker milik user sendiri.
  - **Unslop** (CC BY 4.0): Cantumkan atribusi penulis pada halaman credits.

---

## 7. Roadmap MVP Bertahap (Anti Over-Engineering)

| Fase | Target Deliverable | Kriteria Selesai (*Definition of Done*) |
| :---: | :--- | :--- |
| **Fase 0: Fondasi & Auth** | Monorepo Next.js + Supabase (Auth `getClaims`, RLS multi-tenant, 3 Storage Buckets, skema DB + `supabase_audit.py` 0 temuan) | User bisa login, membuat workspace, dan menyimpan API key BYOK terenkripsi |
| **Fase 1: Living Office Prototype & Visual Gate (4 Hero Characters)** | 1 kantor futuristik 3D (4 zona ruangan) + **4 karakter Style 1 (`.vrm`)** (Aria, Raka, Bima, Arga) + animasi MoCap Mixamo (mengetik, jalan handoff, angkat tangan `!`) + HUD Inspector & toggle `[Mission Control]` | **Checkpoint Visual**: Anda uji langsung di browser. Putuskan tetap **Style 1** atau swap ke **Style 2** sebelum produksi 20 karakter sisanya! |
| **Fase 2: Live OODA Orchestrator & Full 24 Roster** | Lengkapi 24 karakter bernama sesuai gaya visual terpilih + mesin OODA nyata (Gemini API / BYOK) + No Self-Review + Circuit Breaker 3x + Approval Card real-time + `workspace_artifacts` di Private Bucket | 1 prompt nyata berjalan end-to-end: Aria -> Reno -> Raka -> Bima -> Arga -> hasil tersimpan & bisa diunduh |
| **Fase 3: Asset & Office Simulator Forge** | Room Builder (*drag-and-drop* properti 3D kantor), Modular Avatar Customizer (ganti nama/outfit/skill agen), & integrasi generator aset (`pixelfx`, `diorama`, `logo-design`, `motlab`) | User bisa mendekorasi kantornya, mengubah nama/tampilan agen, dan mengekspor aset hasil agen |
| **Fase 4: Sandbox Workers & Monetisasi SaaS** | Worker container terisolasi (Docker/E2B) untuk eksekusi kode & render video, metering kredit/BYOK, paket langganan (Free / Pro / Studio), dan QA Playwright E2E + audit keamanan | Lolos 4-Block Delivery Gate, `sql_audit.py`, `supabase_audit.py`, dan Playwright E2E |
