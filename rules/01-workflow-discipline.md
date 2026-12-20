---
description: Workflow Discipline, Review Gate & Bug Knowledge Management (Always Loaded)
always_apply: true
---

# 01. Workflow Discipline, Review Protocol & Knowledge Base

Dokumen ini mengatur tata kelola pengerjaan tugas oleh AI Agent agar setiap fitur dan perbaikan bug dikerjakan secara terkontrol, aman, dan terdokumentasi.

---

## 1. Protokol Wajib Review Sebelum Development (Review Gate)
Setiap permintaan pengembangan fitur baru, perbaikan bug tampilan, bug logika, maupun adopsi menu baru (seperti `schedule` / jadwal perjalanan) **WAJIB melalui 4 tahapan OODA**:

### Tahap 1: Analisis, Aktivasi Skill & Komparasi Sistem (Observe & Orient)
* **Skill Activation Gate (Universal)**: Cek daftar `adopted_skills` di `session-state.json` (atau `AGENTS.md` lokal), tentukan skill yang relevan untuk tugas ini, dan baca `SKILL.md`-nya sebelum menyusun desain agar bebas *Passive Skill Syndrome*.
* **Add-on Proyek Laravel / MySQL (`adminShuttleV3` - Lewati di Proyek Non-Laravel)**:
  * **Fokus Database**: Periksa skema database `transport_system`. Gunakan file dump SQL (`*.sql`) sebagai sumber referensi.
  * **Komparasi Mendalam**: Bandingkan sistem saat ini (`adminShuttleV3`) dengan sistem referensi legacy (`admin-sunjaya`) pada 4 dimensi: Data Database, Logika Bisnis, Metode & Service, serta Tampilan & UX. Utamakan pola eksisting `adminShuttleV3` (Laporan CSO, layout card seragam, ReportExporter).

### Tahap 2: Penyusunan Dokumen Review & Analisis Dampak (Decide)
Sebelum menyentuh kode aplikasi, AI menyajikan dokumen review kepada pengguna yang berisi:
1. **Status Fitur / Bug Saat Ini & Tabel Terdampak Saat INSERT**:
   * Rincikan tabel-tabel database yang terdampak saat operasi simpan/INSERT pada fitur baru (tabel utama, tabel relasi/pivot, kolom kunci, serta foreign key terkait).
2. **Deklarasi Data Engine Strategy (WAJIB)**:
   * Nyatakan tegas apakah fitur beroperasi via **`PURE DIRECT DB CRUD`** (100% kueri database lokal) atau **`HYBRID / MICROSERVICE API`** (terhubung ke API eksternal/pusat).
   * Konfirmasikan apakah tim backend eksternal **perlu atau TIDAK PERLU** membuat endpoint baru, dan gunakan *Contract-First JSON Payload* bila diperlukan.
3. **Hasil Komparasi, Audit Skenario Celah Lapangan (`[CORE FLOW]` vs `[DI LUAR CORE FLOW]`) & Simulasi Data (WAJIB Tidak Boleh Di-skip)**:
   * Komparasi 4-dimensi dengan sistem referensi (Database, Logic, Service, UI & Reusable Component) bila tersedia.
   * Audit menyeluruh kemungkinan skenario celah lapangan (*edge-cases* lintas stack): sinkronisasi status/state-machine antar-menu (*Single Source of Truth Guard*), batas waktu & timezone dinamis, kesesuaian aksi tombol UI vs backend guard, validasi input ekstrem/negatif/duplikat, risiko *race condition* atau duplikasi log, serta integritas tabel anak/relasi.
   * **Klasifikasi Wajib (`[CORE FLOW]` vs `[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`)**: Pisahkan perbaikan utama pada alur inti (**`[CORE FLOW]`**) dari pengaman/pelengkap di luar alur inti (**`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`**) agar pengguna dapat menyetujui per item dengan jelas.
   * **Simulasi Uji Dampak Berbasis Data Nyata (*Read-Only*) & Matriks Target Perubahan**: Lengkapi setiap temuan dengan tabel simulasi data nyata (`Skenario | Data Uji | Sebelum Fix | Sesudah Fix` untuk `[CORE FLOW]`; `Opsi & Celah | Contoh Data Uji | Dampak Jika Diabaikan | Dampak Jika Diterapkan` untuk `[DI LUAR CORE FLOW]`) serta tabel Matriks Target Perubahan (Endpoint/Halaman, File, Konten Spesifik, Aksi) sebelum menulis kode (detail di `workflows/task-review-protocol.md` Bagian `3A` & `3B`).
4. **Analisis Dampak Sebelum & Sesudah (Before vs After Flow) dengan Analogi Nyata (WAJIB)**:
   * **Analogi Dunia Nyata Sederhana**: Sertakan 1 analogi operasional nyata agar nilai inti (*core values*) fitur langsung dipahami oleh pemangku kepentingan non-teknis.
   * **Before**: Bagaimana sistem/halaman berjalan saat ini beserta kendala/bug-nya.
   * **After**: Bagaimana alur sistem baru setelah fitur diadopsi atau bug diperbaiki.
   * **Dampak**: Komponen apa saja yang terpengaruh (routing, controller, tabel, performa).
5. **Skrip SQL Manual (Jika Dibutuhkan)**:
   * Jika ada pendaftaran menu (`menus`) atau hak akses (`permissions`) yang belum tersedia di DB, sediakan query SQL manual siap pakai untuk phpMyAdmin. **Jangan menyertakan SQL dummy data bisnis dan jangan lakukan injection CRUD langsung ke database**.

### Tahap 3: Menunggu Konfirmasi Pengguna (Approval Gate)
* **DILARANG KERAS** mulai memodifikasi atau membuat file sebelum pengguna menyatakan persetujuan secara eksplisit terhadap hasil review dan alur yang diajukan.

### Tahap 4: Eksekusi Terarah, Evaluasi Celah & Verifikasi Tier 0 (Act)
* Terapkan perubahan sesuai cakupan yang disepakati (*laser-focused*) dengan mematuhi best practice dari `SKILL.md` yang diaktifkan.
* Lakukan **Evaluasi Celah Lintas-Menu (*Post-Fix Field Gap Check*)**: pastikan perubahan/fix bug tidak meninggalkan inkonsistensi di menu/halaman lain maupun hardcode timezone statis.
* Jalankan **Verifikasi Tier 0 (Wajib Otomatis sesuai Stack)**:
  * Syntax lint / typecheck / build (`npm run build` / `tsc --noEmit` / `node --check` / `python -m py_compile` atau `php -l` + `php artisan optimize:clear` khusus Laravel).
  * Mandatory Delivery Gate 4-Blok (`antislop`: 0 em dash, kontras WCAG AA, zero mobile overflow, data riil, tanpa link mati) dan Co-Developer Non-Regression Guard (`git diff`).
  * Pengujian mendalam Tier 1/Tier 2 (Playwright / `qa-kernel.php` / `diorama` QA harness) mengikuti kebijakan [`workflows/post-dev-qa.md`](../workflows/post-dev-qa.md).
* Hapus seluruh berkas sementara di `scratch/`.
* **Penegasan Visual Pasca-Development (Wajib)**: Sebelum menyerahkan hasil akhir, sajikan blok **Before vs. After Diagram + Tabel Cakupan Data Nyata + Cek Paritas Detail Referensi** sesuai **Bagian `9`** di bawah (terapkan *Anti-Bloat Guard* untuk revisi mikro).

---

## 2. Manajemen Kasus Bug ke Knowledge Base (`.agents/knowledge/`)
Setiap kali AI berhasil menyelesaikan perbaikan bug (tampilan, responsive, logic, query DB, atau otorisasi), AI **WAJIB mencatatkan studi kasusnya ke berkas [`.agents/knowledge/bug-cases.md`](../knowledge/bug-cases.md)**:

Format Pencatatan:
1. **ID & Nama Kasus**: Ringkasan singkat bug.
2. **Gejala Masalah (Symptom)**: Apa yang salah pada tampilan/logic (sertakan konteks Before).
3. **Akar Masalah (Root Cause)**: Mengapa bug tersebut terjadi.
4. **Solusi & Penanganan (Fix Applied)**: File yang diubah dan potongan kode perbaikan (After).
5. **Pelajaran untuk Sesi Berikutnya (Key Takeaway)**: Aturan pencegahan agar bug serupa tidak terulang.

---

## 3. Disiplin Batasan Tugas & Kebersihan Repositori
1. **Anti Scope-Creep**: Hanya sentuh file yang relevan dengan tugas yang diminta.
2. **Full English Naming**: Simbol kode (class, function, variable, folder) wajib bahasa Inggris baku.
3. **Bahasa Indonesia**: Khusus untuk label antarmuka pengguna (UI) dan komunikasi di chat.
4. **Keamanan Git**: Berkas aturan, knowledge, `.agents/`, `.agent/`, dan file `.sql` telah dimasukkan ke `.gitignore` dan tidak boleh di-force add ke repositori Git.
5. **Eliminasi Dead Code & Zombie Code**: Dilarang meninggalkan kode mati (*dead code*), logika terbengkalai, atau elemen tampilan sisa iterasi development sebelumnya. Seluruh kode versi lama yang sudah tidak terpakai wajib dihapus tuntas agar basis kode selalu bersih (*clean code*).
6. **Label UI Bersih & Human-Friendly (Bebas Jargon Teknis)**: Dilarang menampilkan detail/jargon teknis kode ke antarmuka pengguna (seperti `Password (16 Karakter):`, `random string 16 karakter acak`, atau `disanitasi dari karakter injeksi`). Label UI, modal, dan pesan sistem wajib menggunakan istilah umum yang bersih dan mudah dipahami manusia (misal cukup `Password :`).

---

## 4. Standar Penulisan Komentar Kode Bersih (Code Comment Hygiene - Anti-Slop)
Setelah review disetujui dan AI mulai menulis kode, perhatikan etika penulisan komentar berikut:

1. **Ringkas, Sederhana & Langsung ke Tujuan**:
   * Komentar kode harus padat (1-2 baris). Jelaskan *apa/tujuan* fungsional blok kode tersebut, bukan mengulang sintaks yang sudah jelas.
2. **Larangan Mutlak Istilah Prompt, Benchmarking Legacy & Meta-Rules AI**:
   * Dilarang menulis nama sistem referensi lama (misal `admin-sunjaya`, `sunjaya_dev`) atau istilah benchmarking (`100% Parity`) di komentar kode produksi.
   * Dilarang mencantumkan referensi aturan internal AI (`RULESCODE.md - Bab 7`, `7 Pilar .agents`), catatan defensif Git (`// Tidak mengganggu commit rekan`), atau narasi percakapan (`// Sesuai diskusi chat`).
   * Dilarang membuat border dekoratif ASCII besar (garis panjang `===`, `---`, blok banner 10 baris). Kode harus bersih dan natural.
3. **Contoh Komparasi Penulisan Komentar**:

* **CSS / Styling**:
  * ❌ *Salah (Slop / Banner Raksasa)*:
    ```css
    /* ==========================================================================
       STANDARISASI KONTRAS & HIRARKI WARNA TABEL LAPORAN (RULESCODE.md - Bab 7)
       3-Tier Luminance Hierarchy:
       1. thead th : Header Kolom Pekat & Berkarakter
       ========================================================================== */
    ```
  * ✅ *Benar (Ringkas & Developer-Friendly)*:
    ```css
    /* Header tabel laporan: styling kontras pekat & tegas */
    ```

* **PHP / Backend Logic**:
  * ❌ *Salah*:
    ```php
    // MENERAPKAN STRICT ARCHITECTURE LAYER BAB 10 DIMANA CONTROLLER MEMANGGIL SERVICE TANPA BYPASS
    ```
  * ✅ *Benar*:
    ```php
    // Ambil rekap transaksi per outlet untuk data laporan
    ```

* **JavaScript / DataTables**:
  * ❌ *Salah*:
    ```javascript
    /* IMPLEMENTASI ZERO-DOUBLE-SCROLL BAB 41 DENGAN UNWRAP TABLE RESPONSIVE DAN SINKRONISASI 3 ARAH */
    ```
  * ✅ *Benar*:
    ```javascript
    // Sinkronisasi scroll horizontal header, body, dan footer
    ```
4. **Standar Zero-Outflow & Anti-Nama Personal (Kode Sumber & Pesan Commit)**:
   * Dilarang keras menuliskan nama personal rekan pengembang, nama proyek/sistem eksternal referensi, maupun rujukan tata kelola internal AI (`.agents`, `RULESCODE.md`, `Pilar X`) pada komentar kode sumber (PHP, JS/TS, Blade, Vue, React, CSS, SQL) maupun di dalam saran pesan `git commit`. Penyebutan kepemilikan/audit hanya boleh ada di dalam folder `.agents/`.
5. **Standar Atomic Commit Per-Fitur / Per-Menu**:
   * Jika working tree memuat perubahan dari `>= 2` fitur atau menu berbeda, **dilarang** hanya menyarankan 1 commit raksasa `git add .`. Pecah saran perintah menjadi `git add <file-spesifik>` + `git commit` terpisah per fitur/menu, dengan memastikan **100% berkas** pada `git status` terpetakan.
   * Gunakan judul commit **1 baris ringkas (`<= 72` karakter)** dengan prefix konsisten (`Feat:`, `Fix:`, `Refactor:`, `Docs:`), dan masukkan berkas bersama (*shared file*) ke commit fitur pertama yang membutuhkannya agar setiap commit tetap utuh dan aman di-revert satuan.

---

## 5. Disiplin Pembersihan Kode Sisa Iterasi (Dead Code Elimination)
Dalam siklus development yang melibatkan revisi bertahap (V1 -> V2 -> V3):
1. **Wajib Purge Saat Iterasi Lanjutan**: Seluruh kode tampilan (Blade/DOM/modal lama), event listener JS, dan method backend usang dari versi sebelumnya yang sudah tidak dipakai lagi **wajib langsung dihapus bersih**.
2. **Anti-Zombie Code**: Dilarang hanya mematikan kode dengan tanda komentar (`//` atau `/* */`).

---

## 6. Audit Non-Regresi Terhadap Commit Rekan Tim (*Co-Developer Commit Protection*)
1. **Pemeriksaan Wajib Sebelum Menyelesaikan Task**: Sebelum menyerahkan hasil pengerjaan, jalankan audit Git (`git blame` / `git diff` / `git log`) pada file yang disentuh untuk memastikan tidak ada logika, fungsi, atau rute milik rekan pengembang lain (seperti riwayat commit `"Hendris"` di `adminShuttleV3`) yang terhapus atau tertimpa.
2. **Prosedur Konfirmasi Human-in-the-Loop**: Jika suatu task mengharuskan penyesuaian pada kode milik rekan tim, AI wajib berhenti dan memaparkan baris terdampak serta *impact analysis* kepada pengguna sebelum melanjutkan.

---

## 7. Standar Batas Baris File (`<= 1.500` Baris), *Rule of 2*, *Grandfather + Boy Scout* & *Zero Logic Drift*
Untuk menjaga keterbacaan jangka panjang, menekan konflik Git tim, dan mencegah lahirnya berkas raksasa (`>= 2.000` baris) pada proyek lintas stack (PHP/Laravel, TypeScript/JavaScript/Next.js/Vue/Nuxt, Python, CSS):
1. **Batas Ukuran Berkas Kode Sumber**:
   * **Sweet Spot (Ideal)**: `200 - 800` baris per file (hindari memecah berlebihan menjadi file mini @30 baris / *premature abstraction*).
   * **Zona Peringatan**: `1.001 - 1.500` baris -> wajib evaluasi rencana pemecahan saat tahap Review Task sebelum menambah fitur baru.
   * **Hard Cap Mutlak**: **`<= 1.500` baris** untuk setiap berkas kode sumber baru maupun hasil refaktor. Dilarang membuat atau menumbuhkan file melewati `1.500` baris.
2. **Protokol *Grandfather + Boy Scout* untuk File Legacy**:
   * Berkas eksisting yang sudah terlanjur `> 1.500` baris (dapat dicatat di `.agents/file-size-baseline.json`) **tidak perlu dibongkar mendadak** guna mencegah risiko regresi.
   * Namun setiap fitur atau penambahan baru pada domain tersebut **wajib diekstrak ke sub-service / helper / sub-modul terpisah**, sehingga jumlah baris berkas legacy tidak boleh bertambah lagi.
3. **Protokol Modul Reusable (*Rule of 2* & *No Hidden Globals*)**:
   * Logika, helper, formula, query lookup, atau komponen UI yang dipakai oleh **`>= 2` menu/halaman** wajib dipusatkan **1 kali** di lokasi bersama (`app/Support/`, `app/Repositories/Shared/`, `src/lib/`, `src/components/shared/`, `public/js/apps/shared/`) dengan parameter eksplisit tanpa ketergantungan global tersembunyi.
4. **Jaminan Mutlak Preservasi Logic & Output (*Zero Logic Drift*)**:
   * Pemecahan file atau ekstraksi modul **dilarang mengubah hasil kalkulasi, struktur payload JSON/API, status HTTP, urutan data, maupun tampilan UI**; perilaku sebelum dan sesudah wajib 100% identik.
   * Jalankan verifikasi otomatis `node .agents/scripts/check-file-size.mjs --changed` (atau skrip lokal proyek jika tersedia) sebelum menyerahkan kode.

---

## 8. Pre-Flight Flow-Code Atlas, *Zero-Bypass Hulu-ke-Hilir* & Continuous Flow Enrichment (Wajib Saat Uji Browser / E2E Lintas-Proyek)
Untuk mempercepat pengujian E2E / Playwright visual, menekan konsumsi token, mencegah pola lambat (*buka browser -> mentok di modal/selector tak terduga -> tutup browser -> baca kode -> ulang dari awal*), dan memastikan **0 alur hulu terlewat** di seluruh proyek:
1. **Pelihara & Baca Blueprint Alur E2E Lintas-Menu (*Pre-Flight Atlas First*)**: Setiap proyek dengan alur E2E lintas-menu wajib memiliki 1 dokumen panduan visual lintas-menu (misal `.agents/knowledge/e2e-testing-flow-blueprint.md`) berisi diagram alur hulu-ke-hilir, peta `Tombol Aksi -> Modal/Dialog -> Selector DOM -> Berkas Kode -> Endpoint -> Tabel DB`, dan katalog jebakan testing (*gotchas*). Sebelum membuka browser, AI wajib membaca blueprint ini agar eksekusi browser berjalan **single-pass tanpa tutup-buka ulang**.
2. **Disiplin Mutlak *Zero-Bypass Hulu-ke-Hilir***: Setiap transisi status yang memiliki tombol/fitur nyata di antarmuka admin **wajib diuji nyata lewat UI dari hulu ke hilir** - dilarang memakai jalan pintas SQL untuk melompati langkah hulu (misal menembak status transit/delivery via SQL alih-alih menjalankan proses penjadwalan & cetak manifest di UI) karena hal itu menyembunyikan bug integrasi antar-menu. Bantuan SQL manual hanya sah untuk prasyarat eksternal/waktu/flag akun (seperti saldo uji, flag role/agen, simulasi kadaluarsa, atau event dari aplikasi luar).
3. **Validasi Prasyarat Server & Data DB (`SELECT`-Only)**: Cek sebelum eksekusi bahwa dev server aktif, data master/jadwal/tarif/promo/voucher yang akan dipakai benar-benar aktif dan valid pada tanggal uji, serta status akun uji (role/flag/saldo) sesuai skenario.
4. **Kunci Titik Pause & Kebijakan Retensi Data Uji**: Tetapkan sejak awal titik jeda (*pause*) untuk aksi manual/DB eksternal dan apakah data transaksi hasil uji akan langsung dibersihkan atau dipertahankan sementara untuk uji modul hilir (misal seluruh modul Laporan Keuangan).
5. **Continuous Flow & Atlas Enrichment Pasca-Testing**: Setiap kali sesi testing (manual, Tier 1, maupun Playwright) menemukan atau menguji alur, modal, tombol/selector, jebakan (*gotcha*), atau pembaruan aturan bisnis yang belum tercatat atau masih usang di *Pre-Flight Atlas* maupun dokumentasi menu terkait, agen **WAJIB langsung memperbarui keduanya** dan menjalankan sinkronisasi/sanitasi dokumentasi sebelum menutup sesi testing.
6. **Standar Visual Chrome 100% Fit Layar & Anti-Save Password**: Setiap uji visual Playwright wajib memakai jendela **100% maximized fit** (CDP `Browser.setWindowBounds({ windowState: 'maximized' })` lalu cocokkan `page.setViewportSize` ke `window.outerWidth` x `window.outerHeight - 110` di MCP, atau `--start-maximized` + `viewport: null` di standalone; dilarang hardcode `setViewportSize(1440, 900)` yang memotong layar laptop DPI) serta **dilarang pernah menekan `Save`** pada popup *"Save password?"* Chrome.
7. **Zero-Overlap**: Detail kredensial, skrip teknis, dan daftar file spesifik proyek tetap disimpan di workflow/dokumentasi lokal proyek masing-masing (misal `.agents/workflows/playwright-testing.md`).

---

## 9. Penegasan Ulang Visual Pasca-Development: Diagram Before vs. After, Cakupan Data Nyata & Cek Paritas Detail Referensi
Karena rencana (*planning*) sebelum coding sering dibaca sekilas oleh pengguna, setiap kali **development fitur baru, perubahan filter/query, atau perbaikan bug selesai dikerjakan**, agen **WAJIB menyajikan 3 blok penegasan ulang pasca-development** di respon akhir (bersifat *additive* tanpa mengulang atau tumpang tindih dengan Review Gate sebelum coding):
1. **Diagram Visual Before vs. After (`mermaid` `flowchart LR` / `TD`)**: Gambarkan ringkas alur perilaku sistem **SEBELUM** perubahan vs **SESUDAH** perubahan agar pengguna langsung menangkap inti perubahan secara visual dalam 5 detik.
2. **Tabel Perbandingan Before vs. After & Cakupan Data Nyata (*Scope & Filter Reality Check*)**:
   - Wajib mencantumkan kolom: **`Aspek / Filter / Fitur | Sebelum (Before) | Sesudah (After) | Data yang Tampil vs. Sengaja Dikecualikan`**.
   - Nyatakan secara gamblang batasan filter/channel/status aktual di kode (contoh: *"Semua channel `order_from` (Outlet, Online, Agent, OTA) & semua status (Unpaid/Pending/Paid/Cancel) tampil, bukan hanya Go Show/Outlet saja"*), sehingga tidak ada lagi salah paham akibat filter tersembunyi.
3. **Tabel Cek Paritas Detail Sistem Referensi (*Reference Parity Check* - Wajib Bila Mengadopsi / Memperbaiki Fitur dari Sistem Lama atau Modul Serumpun)**:
   - Wajib mencantumkan kolom: **`Detail / Field / Kolom Kunci | Sistem Referensi / Ekspektasi | Kondisi di Sistem Saat Ini | Status (Sudah Sinkron / Ditambahkan / Sengaja Beda)`**.
   - Sorot detail granular yang rawan terlewat (contoh: pemecahan `order_via` Mobile menjadi `Android` / `iOS` via kolom `device_type`, kolom nominal/diskon, status default, atau tombol aksi di modul serumpun) agar tidak ada satu pun detail penting yang tertinggal diam-diam.
4. **Anti-Bloat Guard**: Untuk revisi mikro (perbaikan typo 1 baris, warna, atau padding CSS kecil), lewati diagram Mermaid & tabel paritas dan cukup tampilkan tabel mini 2 baris (`Before | After`). **Wajib penuh (Diagram + Tabel Cakupan + Cek Paritas bila ada referensi)** untuk setiap fitur baru, perubahan query/filter/status, perubahan alur bisnis, maupun fix-bug multi-file.

---

## 10. Protokol Docs-First Retrieval, Sibling-Menu Reference-First & Blast-Radius Check
Untuk menghemat token, menjaga konsistensi pola antar-modul, dan mencegah regresi komponen bersama pada proyek lintas stack:
1. **Docs-First Retrieval (Anti Blind-Search)**: Sebelum melakukan `grep` liar ke seluruh repositori, baca dulu dokumentasi modul/menu terkait (`.agents/menu-docs/`, `README` modul, atau `graphify-out/` bila tersedia) sebagai peta target berkas.
2. **Sibling-Menu Reference-First (*Delta-Only Mindset*)**: Saat membangun atau memperbaiki halaman/modul yang punya saudara terdekat di proyek yang sama (misal laporan baru, modul CRUD baru, atau halaman dashboard sejenis), baca lebih dulu pola terverifikasi dari modul saudara tersebut lalu kerjakan hanya penyesuaian (*delta*) spesifik modul target.
3. **Shared Blast-Radius Check**: Bila perubahan menyentuh tabel, service, helper, modal, atau komponen bersama (`shared/`), periksa daftar seluruh pemakai (*consumers*) atau peta dependensi sebelum mengedit agar 0 regresi di halaman tetangga.
4. **Self-Enrichment Pasca-Task**: Jika saat development atau QA ditemukan endpoint, file, modal, atau aturan bisnis baru yang belum tercatat pada dokumentasi modul/atlas proyek, langsung perbarui dokumentasi tersebut secara *additive* agar sesi berikutnya tetap akurat tanpa ulang baca dari nol.

