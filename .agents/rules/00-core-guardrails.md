---
description: Core Guardrails & Absolute Invariants (Always Loaded, < 20 KB Zero-Truncation)
always_apply: true
---

# 00. Core Guardrails (Aturan Mutlak & Larangan Keras)

Dokumen ini memuat **19 invarian mutlak** yang wajib dipatuhi setiap AI Agent dan pengembang. Catatan: istilah `.agent` dan `.agents` adalah identik.

---

## 1. Database & Migrasi (Zero-Direct-CRUD & Fallback Feedback Policy)
1. **Ground-Truth Skema**: Pada proyek dengan dump SQL (`transport_system-*.sql` / `sunjaya_dev_*.sql`), baca berkas dump sebagai sumber kebenaran struktur tabel, relasi, dan tipe data tanpa menebak.
2. **Zero-Direct-CRUD**: Pada proyek MySQL/PostgreSQL/phpMyAdmin, **DILARANG KERAS** mengeksekusi query mutasi (`INSERT`, `UPDATE`, `DELETE`, `ALTER`) langsung ke database lokal (baik di review, dev, maupun skrip `scratch/`).
3. **Fallback Feedback**: Jika data/permission/menu belum tersedia di DB, **DILARANG** melakukan *silent bypass* atau mock data tiruan di controller; berikan laporan transparan + query SQL manual siap eksekusi di phpMyAdmin (khusus setup menu/permission, bukan dummy data bisnis).
4. **Dilarang Migrasi Otomatis**: Dilarang menjalankan `php artisan migrate`, `migrate:fresh`, `migrate:rollback`, atau `migrate:reset`. File migrasi (`Schema::create`) disiapkan secara statis sebagai sinkronisasi skema kode.

## 2. Review Gate Sebelum Development (Human-in-the-Loop)
Setiap pengembangan fitur baru, fix bug, maupun penambahan menu **WAJIB** dimulai dari Review Task. **DILARANG KERAS** membuat atau mengedit file aplikasi sebelum ada konfirmasi "setuju" eksplisit dari pengguna.

## 3. Penyelarasan Sistem & Larangan Bypass (Security & Integrity)
1. Utamakan pola dan komponen eksisting yang sudah teruji di proyek aktif sebelum meniru sistem legacy.
2. **DILARANG** mem-bypass otorisasi RBAC (`permission(...)`) atau memalsukan data mock di controller.

## 4. Arsitektur & Lapisan Kode (Strict Layer Isolation)
1. **Controller -> Model / Repository**: **DILARANG KERAS**; Controller hanya memanggil **Service**.
2. **Service -> Model / Query Builder**: **DILARANG**; seluruh query DB adalah tanggung jawab **Repository**.
3. **Repository -> Business Logic**: **DILARANG**; Repository khusus mengambil dan menyimpan data.

## 5. Kebijakan Playwright (On-Demand User Request Only)
Playwright MCP atau otomasi browser **HANYA boleh dijalankan jika pengguna meminta secara eksplisit**. Dilarang menjalankan otomasi browser secara inisiatif mandiri atau melakukan penghapusan data permanen (*hard delete*) pada data operasional riil.

## 6. Standar Komentar Kode Bersih, Anti-Slop & Zero-Outflow
1. Tulis komentar ringkas (1-2 baris), fungsional, dan natural untuk developer tim (*no redundant comments*).
2. **DILARANG** menulis banner ASCII panjang, rujukan aturan internal AI (`RULESCODE.md`, `.agents`, `Pilar X`), nama sistem eksternal/legacy, maupun nama personal rekan tim pada kode sumber maupun saran pesan `git commit`.

## 7. Bahasa UI Bersih & Human-Friendly (Anti-Jargon Teknis)
Label form, modal, alert, tombol, dan toast **DILARANG** menampilkan jargon teknis internal (`database`, `query`, `tabel`, `record`, `Password (16 Karakter):`, `random string 16 karakter acak`, `disanitasi dari karakter injeksi`). Gunakan bahasa bisnis umum (misal: `Password :`, *"disimpan menjadi harga tarif operasional"*).

## 8. Eliminasi Dead Code & Zombie Code
Setiap revisi iterasi (V1 -> V2 -> V3), seluruh elemen DOM/modal lama, listener JS, dan method backend usang yang tidak terpakai **WAJIB langsung dihapus bersih**, dilarang hanya dijadikan komentar (`//` atau `/* */`).

## 9. Standar Modular Route Partials (`routes/partials/`)
`routes/web.php` hanya bertindak sebagai aggregator. **DILARANG** menumpuk rute fitur baru langsung ke `routes/web.php`; pecah per resource di `routes/partials/[resource].php`.

## 10. Perlindungan Kode Rekan Tim (*Co-Developer Commit Protection*)
1. **DILARANG** mengubah atau menimpa kode hasil commit rekan pengembang lain (misal riwayat commit `"Hendris"` di `adminShuttleV3`) secara sepihak.
2. Sebelum menyerahkan hasil kerja, jalankan audit Git (`git blame` / `git diff` / `git log`). Jika penyelesaian task terpaksa menyentuh kode rekan tim, **WAJIB STOP**, jelaskan baris terdampak + *impact analysis*, dan minta konfirmasi pengguna.
3. **Commit Mandiri**: Dilarang menjalankan `git commit` atau `git push` otomatis kecuali diminta eksplisit; biarkan perubahan rapi di working tree.

## 11. Bahasa Database (Inggris) vs. Antarmuka (Indonesia)
Nilai penyimpanan DB (*storage layer*: nama hari `Monday..Sunday`, status ENUM `scheduled`/`departed`/`arrived`/`finished`/`canceled`, kode internal) **WAJIB Bahasa Inggris baku**; lapisan tampilan UI **WAJIB Bahasa Indonesia** (atau bahasa lokal aplikasi) yang ramah pengguna.

## 12. Panduan Set Data Uji Manual (*Manual Testing Data Set*)
Setiap selesai membuat atau mengubah form tambah/edit, **WAJIB** sajikan contoh set data uji input form nyata beserta representasi persis kolom & format data yang masuk ke tabel database untuk memudahkan *cross-check* pengguna.

## 13. Import Header (Zero Inline FQCN) & Error Logging Wajib
**DILARANG** menulis inline FQCN (`\Illuminate\Support\Facades\Log::error(...)`, `\Carbon\Carbon::now()`) di dalam method; import via `use` di header file. Setiap *exception* wajib dicatat via `Log::error(...)` dan mengembalikan `ServiceResult::failed(...)` / JSON error terstruktur (*no silent catch*).

## 14. Zona Waktu Dinamis (Anti-Hardcode Timezone)
Seluruh kalkulasi tanggal/waktu backend (`Carbon::now()`) dan helper frontend wajib mengikuti `config('app.timezone')` / `APP_TIMEZONE`. **DILARANG KERAS** meng-hardcode string timezone statis seperti `'Asia/Makassar'`.

## 15. Audit Wajib Skenario Celah Lapangan & Simulasi Data
Pada setiap tahap **Planning, Review, Evaluasi, dan Fix-Bug**, wajib audit: (1) sinkronisasi state-machine lintas menu, (2) batas waktu real-time (`ETD`/kadaluarsa) tanpa *premature lock*, (3) integritas tabel anak & log audit, dan (4) kondisi pinggiran (cetak ulang, batal, ganti armada).
* Pisahkan tegas **`[CORE FLOW]`** (solusi inti) vs **`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`** (lengkap dengan *impact analysis*).
* Sertakan **Simulasi Testing Impact Berbasis Data Nyata (*read-only*)** dalam tabel ringkas sesuai [`workflows/task-review-protocol.md`](../workflows/task-review-protocol.md) Bagian `3B`.

## 16. Kontrak JSON Murni Endpoint GET & DataTables (Zero Raw HTML/Badge)
Endpoint `GET` DataTables, `JsonResource`, dan API list/detail **DILARANG KERAS** mengirim tag HTML (`<span>`, `<a>`, `<div>`, `<i>`, `<button>`) di payload JSON; wajib bungkus `try/catch` + `Log::error(...)` ([`rules/10-architecture.md`](./10-architecture.md) Bag. `5`). Badge, warna, ikon, dan tombol aksi wajib dirender di frontend via `columns[].render` + `escapeHtml()` ([`rules/30-ui-frontend.md`](./30-ui-frontend.md) Bag. `12`).

## 17. Audit Definisi Database View (Anti-Double Join & Anti-Penyensoran Data)
1. Sebelum memakai Database View (`v_...`), baca definisi `CREATE VIEW` pada dump SQL terbaru; **DILARANG** men-join ulang tabel master yang sudah ada di View (anti-2x proses). Jika kolom kurang, ajukan penambahan ke `SELECT` View.
2. **DILARANG** menambah filter `WHERE` kaku/prematur (misal `vehicle_list_id > 0`, `driver_id > 0`) yang menyembunyikan data baru (`NULL`/`0`) dan merusak indeks (~10x lebih lambat).
3. Proyeksikan kolom langsung via `vm.*` dan pertahankan urutan `ORDER BY` bawaan View/SP ([`rules/21-database-reasoning.md`](./21-database-reasoning.md) Bag. `5`).

## 18. Standar Pengujian: Alur UI Browser Nyata (In-Admin) vs. SQL Manual (Out-of-Admin)
1. **In-Admin Flow**: Fitur yang ada di antarmuka web admin wajib diuji nyata melalui browser (Playwright UI Flow); dilarang memakai jalan pintas skrip kernel/SQL injeksi kecuali diminta eksplisit oleh pengguna.
2. **Out-of-Admin Flow (External / Time Blockers)**: Untuk pemicu luar kendali web admin (misal status `arrived` dari aplikasi driver, withdrawal driver, melewati `ETD`, atau callback payment), **DILARANG** memutasi DB langsung; **WAJIB PAUSE** dan sediakan paket query SQL manual siap paste untuk phpMyAdmin lengkap dengan query pemulihan (Kasus #42, SSOT: [`workflows/post-dev-qa.md`](../workflows/post-dev-qa.md)).

## 19. Larangan Hardcode Nilai Fallback Perhitungan Bisnis & Finansial (*Zero Hardcoded Calculation*)
1. **Wajib 100% Data Real**: Seluruh kalkulasi harga, tarif, komisi, diskon, biaya layanan, pajak, margin, denda, refund, insentif, dan rate CPM/payout **WAJIB** bersumber 100% dari data real database/master/konfigurasi. **DILARANG KERAS** menyematkan angka fallback hardcode saat data bernilai `0` atau `NULL` (misal `$commission > 0 ? $commission : 30.0`).
2. **Transparansi & Guard `HTTP 422`**: Jika parameter wajib bernilai `0` atau kosong, tampilkan nilai real apa adanya (`0%`/`0`), beri peringatan visual ramah pengguna agar melengkapi Master terkait, dan blokir eksekusi aksi sensitif di backend (`HTTP 422`) (SSOT: [`rules/10-architecture.md`](./10-architecture.md) Bag. `7`).
