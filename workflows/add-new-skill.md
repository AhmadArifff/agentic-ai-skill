# Workflow: SOP Penambahan Skill Baru ke Master Hub (`add-new-skill`)

Prosedur wajib setiap kali pengguna meminta menambahkan skill atau tools baru dari GitHub / npm ke Master Hub `agentic AI`. Tujuannya menjaga repositori tetap ramping, bebas tumpang tindih (*Zero-Overlap*), sinkron 3-arah (`skills/`, `.agents/skills/`, `~/.gemini/config/skills/`), dan otomatis terhubung ke seluruh proyek anak (*Child Spokes*).

---

## Tahap 1: Inspeksi Aman, Audit Ukuran & Zero-Overlap (Anti-Hang, Anti-Bloat)

1. **Inspeksi Metadata Cepat (Dilarang Full Clone Buta)**:
   - Gunakan partial clone metadata-only ke folder scratch:
     ```powershell
     git clone --depth 1 --filter=blob:none --no-checkout <repo_url> "<scratch_dir>"
     git -c core.quotepath=false ls-tree -r --name-only HEAD
     ```
   - **LARANGAN MUTLAK**: Dilarang menggunakan flag `--long` (`-l`) pada `git ls-tree` terhadap `--filter=blob:none` clone karena memicu unduhan ribuan blob satu-per-satu yang menyebabkan hang. Untuk cek ukuran byte per ekstensi, gunakan GitHub Tree API (`https://api.github.com/repos/<owner>/<repo>/git/trees/main?recursive=1`) atau `npm view <pkg> dist.unpackedSize`.
   - Jika upstream meminta instalasi via npm registry (contoh: `@sloemo/diorama`), gunakan `npx --yes <pkg>` dari folder scratch agar `package.json` root tetap bersih.
2. **Audit Mode Integrasi (Ringan vs Hybrid)**:
   - Jika repo berisi aplikasi full-stack atau aset media demo besar (`> 5 MB` seperti `.mp4`, `.jpg` massal, Electron/Vite app), **tawarkan mode Hybrid** ke pengguna:
     - Paket ringan (`SKILL.md`, skrip inti, referensi, lisensi) di `skills/<nama>/`.
     - Aplikasi runnable atau arsip media lengkap di luar repo (`~/<nama>`).
3. **Audit Zero-Overlap & Lisensi**:
   - Bandingkan fungsi skill baru dengan katalog eksisting di `skills/`. Pangkas sub-skill kembar (contoh: tidak menduplikasi `hyperframes*`, `ffmpeg`, `figma`, atau `frontend-design`).
   - Pastikan lisensi dan atribusi upstream (`LICENSE`, `THIRD_PARTY_NOTICES.md`) dipertahankan apa adanya; jangan melabeli ulang koleksi non-MIT sebagai MIT.

---

## Tahap 2: Perakitan Skill & Pendaftaran 5 Titik Tata Kelola

1. **Bangun `skills/<nama>/SKILL.md` (atau `AGENTIC_ROUTING.md` jika `SKILL.md` upstream dibiarkan utuh)**:
   - Sertakan frontmatter YAML (`name`, `description` **standar Zero-Loss Trigger-Only: 180-280 karakter, maksimal 320 karakter**). Frontmatter cukup memuat `[Apa Fungsinya] + [Keunggulan Utama] + [Use when ...]`; **taruh 100% instruksi rinci, checklist, & contoh di isi body `SKILL.md` dan folder `references/`** agar konteks hemat tanpa mengurangi kecerdasan agen.
   - Wajib menyertakan tabel **Zero-Overlap Routing** yang menjelaskan batas tegas terhadap skill serumpun.
   - Wajib lolos Anti-Slop Rule R-02: **0 em dash** pada seluruh prosa yang kita tulis/edit.
2. **Daftarkan Skill Baru pada 6 Titik Hub**:
   - `knowledge/catalog/<klaster>.md`: tambahkan rincian lengkap skill baru pada 1 dari 7 klaster (`01-video-motion-audio.md` s.d `07-governance-mentor-commercial.md`) + perbarui Matriks Keputusan jika relevan.
   - `AGENTS.md`: tambahkan nama skill di baris klaster terkait pada tabel Bagian 4 (jaga `AGENTS.md` selalu **< 20 KB**, di bawah cap 24 KB Antigravity agar 0 byte terpotong).
   - `.agents/README.md`: tambahkan 1 baris tautan di Bagian 5 (*On-Demand Skills*).
   - `01-roles/<tier>/<role>.md`: tautkan skill pada peran spesialis paling relevan (`frontend-engineer`, `multimedia-video-engineer`, `ui-ux-designer`, `ai-engineer`, `backend-engineer`, dll).
   - `scripts/scaffold-spoke.js`: masukkan nama skill ke array `adoptedSkills` pada preset proyek yang relevan di `PRESETS` (atau tambahkan preset baru jika membuka domain baru) agar otomatis ikut teradopsi saat `npm run spoke:scaffold`.
   - `scripts/sync-global-and-spoke.js`: tambahkan ringkasan singkat di item `Katalog Skill Global` jika merupakan skill pilar utama.
   - `knowledge/upstream-repos-registry.md`: catat 1 baris URL GitHub resmi, lisensi, mode penyimpanan (`~/` vs `skills/` vs on-demand), dan perintah clone penuh agar sumber upstream tidak pernah hilang.
   - *(Angka total skill di `AGENTS.md`, `.agents/README.md`, `05-spoke-template/AGENTS.md`, `knowledge/spoke-adoption-guide.md`, `knowledge/hub-and-spoke-sync.md`, dan `~/.gemini/config/rules/agentic-ai-orchestration.md` otomatis disinkronkan oleh skrip pada Tahap 3.)*

---

## Tahap 3: Sinkronisasi 3-Arah, Smoke Test & Gerbang Validasi

1. **Sinkronisasi Global & Spoke (Otomatis Update Angka & 3-Way Copy)**:
   ```powershell
   node scripts/sync-global-and-spoke.js
   ```
   *(Gunakan `node scripts/sync-global-and-spoke.js --force-skills` bila mengubah banyak file internal pada skill yang sudah ada.)*
2. **Validasi Sistem & Integritas Preset (Wajib 100% PASS)**:
   ```powershell
   npm run test:system
   npm run case:validate
   ```
   `test-system.js` otomatis memeriksa:
   - Parity 100% antara `skills/` dan `.agents/skills/` (+ keberadaan `SKILL.md`),
   - 100% nama skill di `scripts/scaffold-spoke.js` (`adoptedSkills`) valid di `skills/`,
   - 0 drift angka skill di seluruh dokumen tata kelola utama,
   - `AGENTS.md < 24.000` byte (0 truncation), 100% skill tercatat di `knowledge/catalog/*.md`, dan seluruh frontmatter `description <= 320` karakter.
3. **Smoke Test Nyata Sesuai Jenis Skill**:
   - Skrip JS/Python: `node --check` dan `python -m py_compile` (bersihkan `__pycache__`).
   - MCP Server: uji JSON-RPC stdio `initialize` + `tools/list`.
   - Web/Local App: uji start singkat + `GET /api/health` pada port sementara lalu hentikan bersih.
   - CLI: uji `<tool> --version` atau perintah pencarian dasar (misal `styles.py search`).
4. **Kebersihan Akhir**:
   - Verifikasi `0` em dash pada file `.md` baru/diedit.
   - Hapus seluruh folder clone sementara di `scratch/`.
   - Cek `git status --short` (jangan commit/push otomatis tanpa instruksi pengguna).

---

## Tahap 4: Protokol Batas Skala & Pemecahan Ulang Otomatis (*Auto-Threshold Scaling Alarm*)

Check #8 pada `npm run test:system` memantau otomatis 3 ambang batas kapasitas setiap kali skill baru ditambahkan. Jika salah satu alarm berbunyi, ikuti prosedur pemecahan terstruktur berikut tanpa merusak proyek eksisting:

| Ambang Batas Terukur | Status | Tindakan Pemecahan Terstruktur Wajib |
| :--- | :--- | :--- |
| **`AGENTS.md >= 18.000 byte`** (batas keras FAIL di `>= 24.000 byte`) | Peringatan Dini -> Keras | Pindahkan detail non-inti ke `rules/*.md` atau `knowledge/catalog/*.md`; pertahankan `AGENTS.md` hanya sebagai Core Router (< 18 KB) agar 0 byte terpotong. |
| **1 file klaster di `knowledge/catalog/*.md` > 30 skill** (misal `01-video-motion-audio.md`) | Peringatan Kepadatan Klaster | Pecah file klaster tersebut menjadi sub-klaster terstruktur (misal `01a-video-engines.md`, `01b-audio-tts-sfx.md`, `01c-social-growth.md`) lengkap dengan Matriks Keputusan baru, lalu perbarui tabel Bagian 4 di `AGENTS.md`. |
| **Total frontmatter `<skills> >= 28.000 kar` (~7.000 token)** (*Zona Kuning*, ~131-180 skill) | Zona Kuning | Aktifkan filter per proyek via `.agents/skills.json` (`include_only` / `exclude`) pada preset proyek baru di `scaffold-spoke.js` agar proyek fokus (misal Laravel/POS) tidak perlu memuat klaster video/3D yang tidak dipakai. |
| **Total frontmatter `<skills> >= 38.000 kar` (~9.500 token)** (*Zona Merah*, > 180 skill) | Zona Merah | Pindahkan klaster domain berat menjadi **Antigravity Plugin Packs** (`~/.gemini/config/plugins/pack-video/`, `pack-3d-game/`, `pack-ai-local/`) agar bisa di-ON/OFF 1 klik di Settings UI Antigravity, serta arsipkan skill lama yang sudah 100% tergantikan. |
