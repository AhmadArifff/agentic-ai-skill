# Blueprint: Clip Content Reward & CPM Campaign Payout Engine

Referensi khusus untuk proyek video clipping, content reward bounty (misal model campaign berbasis CPM/RPM di TikTok, Reels, YouTube Shorts), dan otomasi produksi konten komersial.

---

## 1. Mengapa Banyak Sistem Clip Gagal Menghasilkan Uang?

Secara teknis video berhasil terpotong dan ter-render MP4, tetapi **uang tidak cair** karena 5 kebocoran utama:
1. **Melanggar Syarat Brief Campaign**: Durasi di bawah minimum (misal brief minta >= 15 detik tapi hasil 11 detik), lupa menampilkan logo/CTA wajib, atau memakai kata terlarang -> klaim ditolak moderator brand.
2. **Hook 3 Detik Pertama Lemah**: Penonton langsung *swipe* di detik 0-2 -> *3s Hold Rate* anjlok -> algoritma berhenti mendorong distribusi -> views rendah -> payout CPM tidak tembus batas minimal klaim.
3. **Teks/Subtitel Ketutup UI Platform**: Caption ditaruh terlalu bawah atau kanan sehingga tertutup tombol Like/Comment/Deskripsi TikTok/Reels -> video terasa amatir dan retensi jatuh.
4. **Hanya Produksi 1 Versi**: Mengandalkan 1 sudut edit saja padahal di dunia CPM, performa bersifat *power-law* (1 dari 5-10 klip yang membawa 70%-80% total views).
5. **Tidak Ada Pelacakan Biaya vs Payout**: Kreator/tim tidak sadar biaya render AI/API per klip lebih besar dari estimasi CPM yang realistis.

---

## 2. Desain Fitur/Menu Bernilai Jual Tinggi pada Proyek Clip Content Reward

Saat merancang atau mereview menu pada proyek seperti ini, pastikan 5 blok fitur berikut terpetakan:

### A. Menu Campaign Brief Parser & Payout Rules Lock
- Simpan syarat wajib campaign dalam struktur tervalidasi (bukan catatan teks bebas yang gampang terlewat):
  - `min_duration_sec` & `max_duration_sec`
  - `aspect_ratio` (`9:16` default Shorts/Reels/TikTok)
  - `cpm_rate` (rate per 1.000 views), `min_views_for_payout`, `max_payout_cap`
  - `required_elements` (misal: logo brand di detik ke-X, CTA teks/lisan, hashtag/caption wajib, link bio)
  - `forbidden_elements` (musik berhak cipta, watermark platform lain seperti logo TikTok saat upload ke Reels, klaim menyesatkan)

### B. Menu Hook Lab & Retention Pacing (Mesin Peningkat Views)
- **3-Second Hook Selector**: Minimal 3 opsi pembuka untuk 1 klip sumber (Visual Pattern Interrupt, Pertanyaan Kontras, atau Bukti Hasil Langsung di Detik 0).
- **Dead-Air & Stutter Removal**: Potong jeda hening otomatis (sinergi dengan `herk-edit-kit` / `ffmpeg-skill`) agar tidak ada detik kosong yang memicu *swipe*.
- **9:16 Safe-Zone Overlay Guide**: Area teks wajib berada di zona aman (bebas area atas status bar ~14% dan area bawah caption/tombol ~22% serta sisi kanan ikon ~15%).

### C. Pre-Export Brief Compliance Gate (Pelindung Klaim Payout)
- Sebelum tombol **Export / Submit Claim** aktif, sistem menjalankan pengecekan otomatis:
  - [ ] Durasi masuk rentang `min_duration_sec..max_duration_sec`
  - [ ] Resolusi & rasio sesuai (`1080x1920`, 30/60 fps)
  - [ ] Loudness audio konsisten (target sekitar `-14 LUFS`, bebas *clipping*)
  - [ ] Safe-zone teks/watermark tidak bertabrakan dengan UI platform
  - [ ] Elemen wajib brief (logo/CTA/caption) sudah terpasang
- **Nilai jual nyata**: Setiap klip yang keluar sudah berstatus **Payout-Ready**, memangkas drastis penolakan review campaign.

### D. Multi-Variant Clip Factory (Skala Peluang Outlier)
- Dari 1 video sumber (podcast/interview/produk), izinkan produksi batch 3-5 varian hook/caption dengan biaya marginal rendah agar tim bisa melakukan uji cepat (*rapid A/B testing*) di pasar nyata.

### E. Payout & Unit Economics Dashboard
- Lacak siklus hidup setiap klip: `Draft -> Lolos Compliance -> Uploaded -> Tracking Views -> Eligible Claim -> Paid`.
- Gunakan rumus transparan (via `scripts/value_calc.py cpm`) untuk melihat:
  - `Total Views Aktual` vs `Target Views`
  - `Estimasi Payout Kotor = (Views / 1000) * CPM`
  - `Payout Bersih = Payout Kotor * (1 - Fee%) - Biaya Produksi`

---

## 3. Checklist Review Cepat untuk Fitur Video Campaign

Saat mereview fitur baru di proyek *Clip Content Reward*, cek 3 pertanyaan asam ini:
1. Apakah fitur ini **menaikkan peluang views/retensi** (*3s hold rate*, *completion rate*)?
2. Apakah fitur ini **menurunkan risiko penolakan klaim bayaran** oleh brand/platform?
3. Apakah fitur ini **mempercepat produksi klip per jam** tanpa mengorbankan kualitas brief?

Jika ketiganya "Tidak", pindahkan fitur tersebut ke `[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]` dan dahulukan fitur yang langsung berdampak ke payout.
