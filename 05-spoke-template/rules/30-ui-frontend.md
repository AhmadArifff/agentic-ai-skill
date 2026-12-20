---
description: Frontend UI Standards, Modals, Forms, DataTables & Modularity (< 20 KB Zero-Truncation)
globs: resources/views/**, public/js/**, src/**
---

# 30. Frontend UI, Form, Modal & Modularity Standards

Dokumen ini merangkum 18 standar antarmuka, interaksi modal/form, DataTables, proteksi input, anti Mixed-Content HTTPS, dan modularitas frontend lintas proyek.

---

## 1. Keselarasan Desain & Filter Bar
* Tabel data utama memakai `font-11 text-nowrap`; label deskriptif kecil `font-11 text-muted`.
* Filter bar dibungkus `<div class="card mb-3"><div class="card-body">` dengan grid `row align-items-end g-2`, tombol filter `btn btn-soft-primary w-100 p-2` + `<i class="las la-filter me-2"></i>FILTER`.

## 2. Datepicker pada Modal Form (Anti-Clipping)
DateRangePicker/Datepicker di dalam modal Bootstrap **WAJIB** menetapkan `parentEl: "#modal-container-id"` (`opens: "center"`, `autoUpdateInput: false`, format `DD-MM-YYYY`, separator `" s.d "`) agar kalender tidak terpotong atau tertutup backdrop.

## 3. Form Modal Select & Resilient AJAX Submission
1. **Select2 di Modal**: Wajib set `dropdownParent: $('#modalId')` (atau `$('#modalId .modal-content')`) agar dropdown tidak tertutup backdrop.
2. **Submit Guard**: Disable tombol submit + tampilkan spinner saat AJAX berjalan (anti *double submit*); petakan error validasi `422` ke kelas `.is-invalid` & `.invalid-feedback`.

## 4. Responsivitas Mobile & Tablet
* KPI Cards memakai grid responsif (`col-lg-2 col-md-4 col-sm-6`); kontrol form nyaman disentuh (`p-2` / min-height `38px`); kolom aksi memakai tombol *icon-only* bertitle/tooltip.

## 5. Bahasa Label UI: Bebas Jargon Teknis (Human-Friendly UI)
Label, modal, toast, dan form-text **DILARANG** memuat detail teknis kode/DB (`Password (16 Karakter):`, `random string 16 karakter acak`, `disanitasi dari karakter injeksi`, `database operasional`, `query`, `record`). Gunakan istilah umum yang bersih (misal `Password :`, *"Format nama OTA otomatis disesuaikan ke huruf besar."*).

## 6. Header Halaman & Navigasi Breadcrumb
1. **Halaman Index/List**: Single Title tegas `<h4 class="page-title">DATA {{ strtoupper($title) }}</h4>` **tanpa breadcrumb**.
2. **Halaman Form Tambah/Edit**: Breadcrumb hanya di halaman form dengan link kembali bergaris bawah (`<u>DATA ...</u>`) + status mode (`TAMBAH BARU` / `EDIT [...]`), tanpa tombol sekunder *"KEMBALI KE DAFTAR"*.

## 7. Komponen Input Group (Seamless Pill & Anti-Clipping Datetime)
* Gabungan `.input-group` ber-radius pil (`50rem`): terapkan border-radius kiri `50rem` pada `:first-child`, kanan `50rem` pada `:last-child`, dan `0` pada elemen tengah secara terisolasi di `@push('custom-style')`.
* Input waktu `HH:mm` di dalam `<x-input-group-text type="datetime">` wajib punya `min-width: 90px` (atau `45%`) agar angka menit tidak terpotong.

## 8. Edukasi Antarmuka via Icon Info `(i)` & Tooltip
Untuk konfigurasi bisnis kompleks, tambahkan `<i class="las la-info-circle text-primary font-14" data-bs-toggle="tooltip" data-toggle="tooltip" data-placement="top" title="..."></i>` dan inisialisasi `$('[data-bs-toggle="tooltip"], [data-toggle="tooltip"]').tooltip();`. Taruh kebijakan bisnis di `<select>` form, bukan deretan switch di baris DataTables.

## 9. Proteksi Wrapping Rentang Tanggal (`text-nowrap`) & Kolom Pembuat
* Rentang tanggal/jam wajib memakai `text-nowrap` agar strip `-` tidak memotong teks di tengah angka.
* Gabungkan pembuat & waktu buat dalam 1 sel kolom `DIBUAT OLEH` (`admin_name` di atas `font-11 text-nowrap`, `created_at` di bawah `font-10 text-muted text-nowrap`).

## 10. Halaman Profil Akun Staf & Form Password (2 Kartu Bertumpuk)
* Wrapper terpusat (`col-xl-9 col-lg-10 col-md-11 mx-auto`) berisi 2 kartu vertikal: **Card 1 (`Profile Information`)** & **Card 2 (`Update Password`)** dengan tombol crimson `#c82333` di kanan bawah.
* Field password memakai `.input-group` radius kotak `4px` (tanpa border pemisah antara input dan span eye icon, focus ring `#3b82f6`).
* Feedback memakai `$.toast` mengambang (tanpa banner statis) dan membaca error bag `validateWithBag('updatePassword', ...)` sebelum fallback `$errors->first()`.

## 11. Notifikasi Toast & UX Interaksi Modul Operasional
1. Seluruh feedback simpan/edit/toggle/hapus memakai `toastAlert('success'|'error', msg)` (`top-right`), **dilarang** modal `Swal.fire` sukses/toggle di tengah layar.
2. **Instant Toggle Switch**: Langsung kirim AJAX saat diklik; rollback posisi switch + Toast error jika gagal.
3. **Hapus Data**: Gunakan konfirmasi `actionDelete(endpoint, id)` lalu feedback Toast.
4. **Resiliensi Tab & AJAX**: Kembalikan response via `$this->respond($result)` (dilarang `$result->toArray()` pada `ServiceResult`), panggil `table.columns.adjust().draw()` saat pindah tab, dan selalu guard null (`res.data || []`).

## 12. Rendering DataTables Sisi Klien (`columns[].render` & XSS Escape)
1. Backend mengirim JSON murni tanpa tag HTML (`10-architecture.md` Bag. `5`); frontend merender badge (`bg-soft-*`), ikon, multi-line, dan tombol aksi via `columns[].render(data, type, row)` (pakai `'data': null` untuk gabungan field).
2. **XSS Escape Wajib**: Seluruh teks dinamis dari user/DB wajib dilewatkan `escapeHtml()` sebelum masuk DOM.
3. **Error Handling & Anti-`414`**: Set `$.fn.dataTable.ext.errMode = 'none'` + tangani error lewat Toast; pada `serverSide: true` berkolom banyak (15-39 kolom), pangkas payload `ajax.data(d)` menjadi field inti (`draw`, `start`, `length`, `search.value`, filter form) agar tidak terkena `HTTP 414 URI Too Long`.

## 13. Komponen Modal & Popup Portable Lintas-Halaman (Single Source of Truth)
1. **Anti-Duplikasi 2 Lapis**: Modal dipakai `>= 2` halaman wajib dipusatkan ke 1 Blade partial (`partials/modal-*.blade.php` / `shared/modals/`) + 1 shared JS controller (`public/js/apps/shared/modal-*.js`) dan dimuat 1x via `@pushOnce('custom-script')`.
2. **Isolasi Konteks**: Gunakan prefix ID unik modal (`#modal_plan_*`), CSS terskop ke ID modal (`#modal-plan .select2-container`), ikat `dropdownParent` & `parentEl` ke modal, pasang event idempoten (`.off().on()`), dan bersihkan state pada `hidden.bs.modal`.
3. **Kemandirian & Callback**: Fallback aman jika data master tidak dikirim controller (atau lazy-load AJAX), dan serahkan refresh halaman pemanggil ke callback `onSuccess(res)`.
4. **Audit Siklus Penuh**: Inventarisasi seluruh halaman pemakai (*consumers*) saat Planning, Dev, Fix-Bug, & Evaluasi agar 0 regresi.

## 14. Proteksi Input Real-Time & Nilai Ekstrem (Percent `1..100`, Leading-Zero, Paste & `.input-group`)
1. **Multi-Event Guard**: Ikat validasi pada `input`, `paste`, `blur`, dan `change` (bukan hanya `keyup`/`submit`).
2. **Anti-Leading-Zero**: Normalisasi `clean.replace(/^0+(?!$)/, '')` secara real-time; format ribuan (`.`) untuk nominal Rupiah.
3. **Larangan *Silent Auto-Cap* `60000 -> 100%`**: Saat ganti mode `Rp -> %` atau input di luar `1..100%`, **DILARANG** diam-diam mengubah ke `100` (berisiko diskon gratis 100%); tampilkan `is-invalid` + pesan kontekstual.
4. **jQuery Validate `.input-group`**: Toggle `is-invalid`/`is-valid` pada input standar, tempatkan error setelah `element.closest('.input-group')`, dan gunakan format objek pada `messages` agar tidak menimpa custom rule.
5. **Sinkron Backend**: `FormRequest` wajib memvalidasi rentang nyata per mode tanpa merusak pecahan desimal (`50.5` tidak boleh jadi `505` akibat `dot_replace()`).

## 15. Penataan Tombol Modal Footer (Right-Aligned Clustered Action)
* Footer modal wajib memakai `d-flex justify-content-end gap-2` (dilarang `justify-content-between` kecuali ada tautan navigasi kiri yang disengaja).
* Urutan tombol: **Aksi Utama di kiri dalam kluster** (`SIMPAN PERUBAHAN`), **Tutup/Batal di kanan luar** (`Tutup`).

## 16. Modularitas Frontend, Batas Baris (`<= 1.500` Baris) & *No Hidden Globals*
1. **Batas Ukuran (`src/**`, `resources/views/**`, `public/js/**`)**: *Sweet Spot* `200-800` baris; peringatan `1.001-1.500` baris (evaluasi saat Review); **Hard Cap `<= 1.500` baris** untuk file baru/refaktor. File lama `> 1.500` baris ikut **Grandfather + Boy Scout Rule** (ekstrak fitur baru ke sub-modul terpisah).
2. **Reusable (*Rule of 2*) & Domain Split**: Helper/komponen dipakai `>= 2` halaman wajib dipusatkan (`src/components/shared/`, `src/hooks/`, `public/js/apps/shared/`); halaman kompleks dipecah per domain (`schedule`, `pricing`, `payment`, `detail`, `payload`).
3. **Kontrak *No Hidden Globals* & *Zero Logic Drift***: Modul bersama wajib menerima selector/callback via props/objek `opts` (dilarang hardcode ID DOM tunggal); verifikasi dengan `node .agents/scripts/check-file-size.mjs --changed`.

## 17. Relative-Path Endpoint AJAX/JSON & Anti Mixed-Content HTTPS
Di belakang reverse proxy HTTPS (Nginx/Cloudflare/Vercel), URL absolut `http://...` langsung diblokir browser sebagai **Mixed Content** & gagal mengirim cookie sesi (`credentials: "omit"`).
* Seluruh endpoint `fetch`/AJAX, DataTables, `window.*_CONFIG.endpoints`, `data-*-url`, `<form action>` AJAX, dan URL internal pada payload JSON backend (`invoice_url`, `redirect_url`, `print_url`, `export_url`) **WAJIB** menggunakan relative path (`'/api/...'`, `route('...', [...], false)`, atau `window.location.origin`). Audit di setiap siklus kerja.

## 18. Pewarisan Elemen Tema Global (*Theme Element Consistency*) & *Opt-In* Input Guard
1. **Konsistensi Tema**: Halaman baru/serumpun wajib mewarisi komponen & token tema global (label, input, select, border, warna tombol) tanpa menimpa `color`/`font-weight`/`border-color` bawaan dengan hex hardcode lokal; style lokal khusus spacing/layout halaman.
2. **Opt-In Input Guard**: Sanitasi input real-time lintas halaman (misal `data-person-name` untuk membersihkan angka/simbol pada Nama Orang sambil menjaga posisi kursor & merapikan spasi saat `blur`) dimuat 1x via delegasi event *opt-in* di shared frontend; **dilarang** menempelkannya ke field `username`, kode, alamat, atau catatan.
