# Commercial Core-Value Playbooks (5 Arketipe Mesin Uang Lintas Proyek)

Dokumen ini adalah panduan taktis pendamping [`rules/03-commercial-value-lens.md`](../rules/03-commercial-value-lens.md) dan [`skills/commercial-value-strategist/SKILL.md`](../skills/commercial-value-strategist/SKILL.md). Tujuannya memberi kerangka konkret agar setiap fitur atau menu yang dibangun di proyek apa pun memiliki **nilai jual nyata yang bisa dikonversi menjadi uang**.

---

## 1. Arketipe A: Content / Clip Content Reward & CPM Campaign Engine

**Contoh Proyek**: Platform/tools *Clip Content Reward* (bounty klip TikTok/Reels/Shorts), otomasi video campaign brand, pabrik konten kreator berbasis CPM/RPM.

### Jalur Uang (*Money Path*)
`Brief Campaign -> Riset Hook & Struktur Klip -> Produksi Video Patuh Brief -> Distribusi Multi-Varian -> High Retention & High Views -> Lolos Verifikasi Brand -> Klaim Payout CPM Cair`

### 5 Pilar Nilai Jual yang Wajib Hadir di Fitur/Menu
1. **Brief Compliance Gate (Anti Penolakan Klaim)**:
   - Setiap campaign punya syarat mutlak agar bayaran cair: durasi minimal/maksimal, rasio 9:16, area aman caption/UI (*safe-zone*), logo/watermark/CTA wajib, larangan musik berhak cipta, atau kata kunci wajib.
   - *Fitur bernilai jual tinggi*: Checklist validasi otomatis sebelum render/export sehingga klip tidak ditolak saat pengajuan payout.
2. **3-Second Hook & Retention Engineering**:
   - Di sistem CPM, uang datang dari **views yang bertahan menonton**, bukan sekadar video selesai dirender.
   - *Fitur bernilai jual tinggi*: Generator/selector variasi hook 3 detik pertama (visual + teks + audio punch), potong jeda hening (`herk-edit-kit`), dan pacing cepat 1,5-3 detik per perubahan visual.
3. **Multi-Variant Testing (A/B Klip dari 1 Bahan)**:
   - Satu footage atau 1 brief bisa dipecah menjadi 3-5 sudut hook berbeda untuk memperbesar peluang 1 klip meledak (*outlier*) mengejar target CPM.
4. **Payout & CPM Tracking Transparency**:
   - Menu dashboard menampilkan secara jujur: `Target Views`, `Rate CPM`, `Estimasi Payout Kotor`, `Potongan Fee Platform`, `Biaya Produksi (API/Render)`, dan `Status Kelayakan Klaim` (Draft -> Siap Upload -> Menunggu Verifikasi -> Cair).
5. **Skill Hub Terkait**: `video-retention-engineering.md`, `herk-edit-kit`, `hyperframes`, `ffmpeg-skill`, `instagram-agent`, `earshot`, `voxcpm`, `audio8-tts`, `motionmaxxing`, `hypit`.

### Contoh Kalkulasi Nyata (Transparan, Bebas Halusinasi)
```bash
python -B skills/commercial-value-strategist/scripts/value_calc.py cpm \
  --cpm 2.5 --target-payout 500 --clips 20 --cost-per-clip 1.5 --platform-fee-pct 10
```
Hasil deterministiknya langsung memberi tahu berapa total *views* yang dibutuhkan, rata-rata *views* per klip, dan margin bersih setelah biaya produksi dan potongan platform.

---

## 2. Arketipe B: SaaS / Subscription / Usage-Based Product

**Contoh Proyek**: *Agentic Office OS*, tool AI produktivitas, dashboard analitik berlangganan, generator aset digital.

### Jalur Uang (*Money Path*)
`Visitor -> Demo / Free Trial Cepat (Aha Moment < 2 Menit) -> Aktivasi Fitur Inti -> Batas Kuota / Fitur Pro Alami -> Langganan Berbayar -> Retensi & Upgrade Team`

### 5 Pilar Nilai Jual yang Wajib Hadir di Fitur/Menu
1. **Time-to-First-Value < 2 Menit**: Pengguna baru harus langsung melihat hasil nyata tanpa form panjang yang membingungkan.
2. **Packaging Tier yang Masuk Akal**:
   - Tier **Free**: Cukup bagus untuk membuktikan nilai produk (misal template dasar + kuota terbatas).
   - Tier **Pro**: Membuka kecepatan, skala, ekspor resolusi tinggi/tanpa watermark, atau otomasi lanjutan.
   - Tier **Team/Business**: Kolaborasi multi-user, RBAC, audit log, dan *priority quota*.
3. **Unit Economics Guard (Anti Tekor Biaya AI/Cloud)**:
   - Setiap fitur yang memanggil API AI, rendering video/3D, atau storage besar wajib memiliki *usage meter* / *rate limit* agar 1 pelanggan berbayar tidak menggerus margin seluruh bisnis.
4. **Export & Proof-of-Value**: Hasil kerja yang bisa langsung dibagikan/diekspor (PDF, MP4, Excel, link publik) memicu efek viral alami (*product-led growth*).
5. **Cek Margin Otomatis**:
   ```bash
   python -B skills/commercial-value-strategist/scripts/value_calc.py saas \
     --price 19 --api-cost 4.5 --fixed-cost 120 --users 50
   ```

---

## 3. Arketipe C: E-Commerce / Marketplace / POS

**Contoh Proyek**: Toko online (*E-Comerce-BucketFlowers*), sistem kasir POS jasa/retail, pemesanan tiket/produk online.

### Jalur Uang (*Money Path*)
`Katalog Jelas -> Tambah Keranjang Tanpa Friksi -> Upsell/Bundel Relevan -> Checkout Cepat (QRIS/Midtrans/Ongkir Transparan) -> Order Selesai -> Repeat Order`

### Pilar Nilai Jual Utama
- **Zero Friction Checkout**: Minimalkan langkah wajib, tampilkan total + ongkir di muka tanpa biaya kejutan di akhir.
- **Natural AOV Lift**: Rekomendasi pelengkap relevan (misal kartu ucapan/wrap di toko bunga, paket hemat di POS) tanpa pop-up mengganggu.
- **Akurasi Stok & Atomic Locking**: Mencegah *overselling* dan refund yang merusak kepercayaan pelanggan.
- **Retensi**: Riwayat pesanan rapi + tombol pesan ulang 1 klik.

---

## 4. Arketipe D: Operasional Internal / B2B Enterprise (Revenue Protection & White-Label)

**Contoh Proyek**: `adminShuttleV3`, sistem manajemen armada/tiket/kargo, ERP internal perusahaan.

### Jalur Uang (*Money Path*)
`Validasi & Automasi Operasional -> Cegah Kebocoran Omzet + Percepat Layanan Loket -> Laba Bersih Naik + Aset Sistem Siap Dijual Ulang (White-Label)`

### Pilar Nilai Jual Utama (Tanpa Merusak Layar Staf!)
1. **Revenue Leakage Prevention**: Mencegah salah hitung tarif, tiket/kursi ganda, insentif supir terhitung 2x, atau celah pembatalan tanpa otorisasi.
2. **Throughput & Kecepatan Staf**: Memangkas klik berulang di loket (misal modal reusable, auto-isi, cetak manifest instan) sehingga 1 staf melayani lebih banyak transaksi per shift.
3. **Auditability untuk Pemilik Bisnis**: Laporan finansial akurat, ekspor Excel cepat (`FastXlsxWriter`), dan rekam jejak transaksi jelas untuk pengambilan keputusan manajemen.
4. **Sellable Asset Mindset**: Menjaga konfigurasi (nama perusahaan, timezone, tarif, rute) tetap dinamis di database/env agar sistem bernilai tinggi jika suatu saat dilisensikan ke perusahaan lain.

---

## 5. Arketipe E: Proyek Klien / Agency / Portofolio Komersial

**Contoh Proyek**: Website company profile, landing page produk, aplikasi custom pesanan klien, prototipe demo untuk investor.

### Jalur Uang (*Money Path*)
`Demo 60 Detik yang Meyakinkan -> Klien Paham ROI Langsung -> Persetujuan Cepat & Pembayaran Tepat Waktu -> Peluang Retainer / Proyek Lanjutan`

### Pilar Nilai Jual Utama
- **Bahasa Manfaat di Atas Jargon Teknis**: Presentasikan fitur dari sudut pandang hasil bisnis klien (hemat jam kerja, tambah prospek, cegah salah catat).
- **Zero-Slop Visual Credibility**: Tampilan bersih, kontras WCAG AA, responsif ponsel, tanpa data dummy memalukan.
- **Handover Profesional**: Dokumentasi ringkas + panduan uji manual agar klien langsung bisa memakai dan melihat kualitas kerja Anda.

---

## 6. Matriks Penilaian Prioritas Fitur (Anti Buang Waktu di Fitur Tidak Laku)

Gunakan `value_calc.py score` untuk membandingkan ide fitur secara objektif (skala 1-5):
- **Revenue / Payout Impact (`1-5`)**: Seberapa langsung fitur ini mendatangkan uang atau menyelamatkan omzet?
- **Conversion / Retention Lift (`1-5`)**: Seberapa besar ia menaikkan views/retention/checkout/kecepatan kerja?
- **Differentiation (`1-5`)**: Seberapa kuat ia membedakan produk dari kompetitor biasa?
- **Implementation Effort (`1-5`, 5 = paling berat)**: Seberapa besar waktu/biaya membangunnya?

**Klasifikasi Otomatis**:
- `CORE_MONEY_MAKER`: Wajib kerjakan dulu di fase ini.
- `HIGH_LEVERAGE_UPGRADE`: Kandidat kuat iterasi berikutnya.
- `SUPPORTING_INFRA`: Kerjakan hanya jika menjadi syarat teknis fitur inti.
- `DEFER_LOW_ROI`: Tunda agar fokus dan waktu tidak habis untuk fitur yang tidak menghasilkan uang.
