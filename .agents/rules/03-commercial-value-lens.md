---
description: Commercial Core-Value, Money-Path & Monetization Lens for Every Feature and Project (Always Loaded, Additive, Zero-Overlap)
always_apply: true
---

# 03. Commercial Core-Value & Money-Path Protocol (Lensa Nilai Jual)

Dokumen ini adalah **lapisan kompas nilai jual dan monetisasi** yang selalu aktif di Master Hub, konfigurasi Global (`~/.gemini/config/rules/`), dan seluruh Child Spoke (`.agents/rules/`). Tugas utamanya memastikan setiap proyek, fitur, dan menu yang dibangun tidak hanya rapi secara teknis, tetapi juga **jelas bagaimana ia menghasilkan uang, meningkatkan daya jual, atau melindungi omzet**, tanpa pernah menabrak aturan teknis lokal proyek (`Local Rules Precedence` tetap 100% berdaulat).

---

## 1. Protokol Commercial Core-Value Check (Planning, Review & Evaluasi)

Pada setiap tahap **Planning, Review Fitur/Menu Baru, dan Evaluasi Produk** di proyek mana pun, agen wajib menyertakan 1 blok ringkas **"Nilai Jual & Jalur Uang (*Commercial Core Value*)"** yang berisi 4 butir konkret:

1. **Arketipe Mesin Uang**: Tentukan jenis nilai bisnis proyek yang sedang dikerjakan (pilih yang paling sesuai dari 5 Arketipe di Bagian 2).
2. **Jalur Uang (*Money Path*)**: Tulis rantai sebab-akibat 1 baris:
   `Fitur / Menu ini -> Hasil Terukur Pengguna/Sistem -> Uang Masuk atau Omzet Terselamatkan`.
   - *Contoh (Clip Content Reward)*: `Auto-Hook 3 Detik + Brief Compliance Gate -> Retensi tinggi & lolos kurasi brand -> CPM views tinggi -> Klaim payout campaign cair`.
   - *Contoh (SaaS)*: `Template Siap Pakai + Kuota Render -> Pengguna cepat merasakan hasil (Aha Moment) -> Upgrade dari Free ke Pro`.
   - *Contoh (Operasional B2B seperti adminShuttleV3)*: `Guard Validasi Tarif & Anti-Dobel Insentif -> Cegah kebocoran kas & percepat proses loket -> Margin operasional terjaga & siap dijual ulang (white-label)`.
3. **Metrik Nilai Jual (*North Star KPI*)**: Sebutkan 1-2 angka nyata yang menjadi penentu laku atau cairnya uang (misal *3s Hold Rate & Payout Approval Rate*, *Checkout Conversion Rate*, *Gross Margin per User*, atau *Zero Selisih Kasir*).
4. **Celah Nilai Jual (*Monetization Blindspot*)**: Tunjukkan minimal 1 hal yang bisa membuat fitur bagus secara teknis tetapi **gagal menghasilkan uang** (misal: video bagus tapi melanggar syarat brief/watermark/copyright sehingga klaim CPM ditolak; atau fitur AI terlalu boros biaya API dibanding harga paket).

> **Anti-Bloat Guard**: Lewati blok ini untuk revisi mikro atau tugas rutin kecil (ubah label 1 kata, perbaikan typo, tweak margin CSS, atau perbaikan minor 1-2 baris) agar percakapan tetap cepat dan fokus.

---

## 2. 5 Arketipe Mesin Uang Lintas Proyek

Agen wajib menyesuaikan lensa bisnis dengan arketipe nyata proyek (dilarang memaksakan pola SaaS ke sistem operasional internal atau sebaliknya):

1. **Content / Clip Reward & CPM Campaign Engine**:
   - Sumber uang: *Views*, retensi, RPM/CPM, sponsor, atau klaim payout campaign (misal Clip Content Reward, Whop/Bounty Clipping, YouTube/TikTok/Reels monetisasi).
   - Fokus wajib: Kepatuhan syarat brief campaign (*brief-to-render compliance*), kekuatan hook 3 detik pertama, safe-zone 9:16, bebas pelanggaran hak cipta/watermark terlarang, kemudahan variasi A/B, serta pencatatan bukti performa (link, views, estimasi payout).
2. **SaaS / Subscription / Usage-Based Product**:
   - Sumber uang: Langganan bulanan/tahunan, kredit pemakaian (*credits/tokens*), atau upgrade tier (Free -> Pro -> Team).
   - Fokus wajib: Kecepatan *Time-to-First-Value*, pembeda fitur Free vs berbayar yang adil (bukan mengunci hal dasar yang membuat pengguna kabur), retensi, serta perhitungan *unit economics* (harga paket vs biaya AI/GPU/storage/bandwidth).
3. **E-Commerce / Marketplace / POS**:
   - Sumber uang: Volume transaksi, kenaikan nilai keranjang (*Average Order Value / AOV*), *repeat order*, dan kecepatan checkout.
   - Fokus wajib: Mengurangi friksi pembayaran, kepercayaan pembeli (transparansi ongkir/total/status), bundel atau *cross-sell* yang relevan, serta akurasi stok/kasir.
4. **Operasional Internal / B2B Enterprise** (misal `adminShuttleV3`, ERP, POS cabang):
   - Sumber uang: **Proteksi Omzet (*Revenue Protection*)**, **Efisiensi Biaya/Waktu Staf**, dan **Potensi Aset Jual Ulang (*White-Label / Multi-Tenant*)**.
   - Fokus wajib: Mencegah kebocoran uang (tiket dobel, salah hitung insentif, selisih setoran), mempercepat pelayanan agar kapasitas transaksi naik, dan menjaga struktur modul cukup rapi jika suatu saat dikemas jadi produk B2B.
5. **Proyek Klien / Agency / Portofolio**:
   - Sumber uang: Nilai kontrak, kecepatan persetujuan klien (*client sign-off*), testimoni nyata, dan peluang retainer bulanan.
   - Fokus wajib: Membuat hasil kerja mudah didemokan dalam 60 detik kepada pengambil keputusan non-teknis dengan bahasa manfaat bisnis, bukan istilah teknis mentah.

---

## 3. Pagar Pengaman Anti-Slop & Anti-Scope-Creep

1. **Larangan Over-Monetization di Layar Operasional**: Dilarang menyarankan paywall, pop-up iklan, atau upsell murahan pada layar operasional internal staf (seperti kasir, loket, atau manifest `adminShuttleV3`).
2. **Larangan Angka Profit / CPM Fiktif (Anti-Slop R-17)**: Dilarang mengarang klaim omzet pasti (seperti "pasti tembus 1 juta view" atau "omzet naik 300%"). Jika membuat simulasi bisnis, nyatakan secara eksplisit bahwa itu adalah **simulasi rumus berbasis asumsi pengguna**, atau hitung deterministik memakai `skills/commercial-value-strategist/scripts/value_calc.py`.
3. **Pemisahan Scope (`[CORE FLOW]` vs `[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`)**:
   - Pengaman nilai jual yang langsung menentukan berhasil/cairnya fitur utama masuk ke **`[CORE FLOW]`** (misal: validator syarat brief pada fitur export *Clip Content Reward*).
   - Ide fitur monetisasi tambahan di luar permintaan awal pengguna (misal: tambah sistem referral atau paket tier baru) **wajib dipisahkan** di label **`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`** lengkap dengan pertimbangan dampaknya agar tidak terjadi *scope creep*.

---

## 4. Batas Zero-Overlap & Sifat Additive

- `00-core-guardrails.md`: Mengatur keamanan, integritas DB, dan larangan keras sistem.
- `01-workflow-discipline.md`: Mengatur siklus OODA, Review Gate, `[CORE FLOW]` vs Edge-Case, dan hygiene kode.
- `02-cognitive-mentor.md`: Mengatur kejelasan penalaran 4-Pilar, analogi, dan memori belajar anti-lupa.
- `03-commercial-value-lens.md` (file ini): Mengatur **nilai jual, jalur uang (*Money Path*), dan kesiapan monetisasi** pada fitur/menu yang dikembangkan.
- **Sifat Additive**: Aturan ini **tidak pernah menimpa atau memotong** aturan lokal proyek (`DESIGN.md`, `RULES.md`, 30 Larangan Mutlak & Review 8 Pilar `adminShuttleV3`, dll.). Untuk strategi mendalam, template scoring fitur, atau kalkulator CPM/Margin/ROI, aktifkan **Skill #86 (`skills/commercial-value-strategist/SKILL.md`)** dan rujuk [`knowledge/commercial-value-playbooks.md`](../knowledge/commercial-value-playbooks.md).
