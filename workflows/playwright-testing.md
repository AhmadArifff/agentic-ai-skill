# SOP: Pengujian Otomasi Browser Playwright (On-Demand User Request Only)

Dokumen ini memuat standar operasional pelaksanaan pengujian browser menggunakan **Playwright** pada sistem **adminShuttleV3**.

---

## 🚨 1. Syarat Mutlak Pengaktifan (*Activation Gate*)
* **HANYA DIGUNAKAN ATAS PERMINTAAN EKSPLISIT PENGGUNA**:
  - Playwright **TIDAK BOLEH** dijalankan secara otomatis atau inisiatif mandiri oleh AI.
  - AI hanya boleh mengaktifkan tool Playwright jika pengguna secara spesifik meminta (contoh: *"tolong tes pakai playwright"*, *"coba cek tampilan halaman ini dengan playwright"*, *"verifikasi alur form dengan playwright"*).

---

## 🔐 2. Kredensial Otentikasi Resmi
Saat pengujian Playwright diminta, gunakan akun uji lokal proyek yang sesuai (atau matriks akun uji di dokumentasi proyek lokal, misal akun admin & akun staf operasional untuk menguji batas RBAC).

---

## 🧭 2B. Pre-Flight Flow-Code, Modal & Data Readiness Gate (Wajib Sebelum Buka Browser)
Untuk mencegah pola lambat (*buka browser -> mentok di selector/modal/data kosong -> tutup browser -> ulang*), jalankan **5 Cek Wajib Read-Only** sebelum membuka jendela browser:
1. **Atlas & Dokumentasi Modul**: Baca dokumen alur E2E/blueprint modul terkait (`.agents/knowledge/e2e-testing-flow-blueprint.md` atau `.agents/menu-docs/`) untuk mengetahui urutan hulu-ke-hilir, tombol pemicu, dan selector modal.
2. **Kesiapan Dev Server**: Pastikan server aplikasi lokal aktif dan dapat diakses pada port target.
3. **Kesiapan Data Prasyarat (`SELECT`-Only)**: Verifikasi bahwa master data, jadwal, tarif, promo, atau saldo akun uji yang dibutuhkan skenario benar-benar aktif pada tanggal uji (dilarang menebak).
4. **Kesesuaian Role Akun Uji**: Pastikan role & flag akun uji sesuai skenario (misal uji admin vs uji staf terbatas untuk memverifikasi RBAC `403`).
5. **Kunci Titik Pause & Kebijakan Data Uji**: Tetapkan titik *pause* bila butuh aksi eksternal/SQL manual, serta apakah data uji dibersihkan langsung atau dipertahankan sementara untuk uji modul hilir.

> **Standar Layar & Keamanan Sesi**: Gunakan jendela 100% maximized fit (jangan hardcode ukuran kecil yang memotong layar laptop DPI), jangan pernah klik `Save` pada popup *"Save password?"* Chrome, dan perbarui Atlas/dokumen modul jika menemukan *gotcha* baru (*Continuous Flow Enrichment*).

---

## 📋 3. Alur Kerja Pengujian Playwright

```
┌────────────────────────────────────────────────────────┐
│ 1. Pengguna Meminta Pengujian Browser via Chat         │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 2. Cek Server Lokal (Pastikan php artisan serve aktif) │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 3. Akses Halaman Login & Isi Kredensial               │
│    Username: superahmad | Password: password123        │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 4. Verifikasi Navigasi Dashboard & Buka Halaman Target │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 5. Inspeksi Visual, Form, DataTables, & Console Error │
│    - Cek apakah tabel/data ter-render sempurna         │
│    - Cek anti-clipping pada datepicker / modal         │
│    - Pantau adanya error 404/500 di console/network    │
└───────────────────────────┬────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────┐
│ 6. Tutup Sesi Browser & Laporkan Hasil ke Pengguna     │
└────────────────────────────────────────────────────────┘
```

---

## 🛠️ 4. Checklist Verifikasi Saat Sesi Playwright
1. **Console Error**: Pastikan tidak ada `Uncaught TypeError`, file `.js` gagal load, atau response API `500 Internal Server Error`.
2. **DataTables AJAX**: Pastikan data terisi, pagination dan search berfungsi, serta kalkulasi total pada `tfoot` terhitung.
3. **Form & Modal**: Pastikan modal terbuka sempurna, tidak ada dropdown/datepicker yang terpotong tepi layar (*clipping*).
4. **Keamanan Mutasi**: Dilarang mengeksekusi penghapusan data permanen (*hard delete*) pada data operasional riil selama pengujian.
