---
name: commercial-value-strategist
description: Commercial Core-Value, Money-Path & Monetization Strategist across all project archetypes (Clip Content Reward & CPM campaign payout optimization, SaaS pricing & unit economics, E-Commerce/POS conversion & AOV, B2B operational revenue protection & white-label packaging, and agency client ROI). Pairs with always-on rules/03-commercial-value-lens.md and business-sales-manager with zero overlap against local project rules. Includes zero-dependency Python CLI scripts/value_calc.py for deterministic CPM payout targets, SaaS margin/break-even modeling, and objective feature ROI scoring. Use when planning, reviewing, evaluating, or designing monetizable core value for any feature, menu, video campaign app, SaaS tier, or operational system.
---

# Commercial Value Strategist (Skill #86)

Skill ini membantu memastikan **setiap proyek, fitur, dan menu yang dikembangkan memiliki nilai jual konkret (*Commercial Core Value*)** yang dapat menghasilkan uang atau melindungi omzet secara terukur, sambil tetap mematuhi 100% aturan teknis lokal proyek (*Local Rules Precedence*).

> **Pasangan Always-On**: Bekerja bersama [`rules/03-commercial-value-lens.md`](../../rules/03-commercial-value-lens.md) (ringkasan always-on) dan [`knowledge/commercial-value-playbooks.md`](../../knowledge/commercial-value-playbooks.md) (peta 5 arketipe). Baca referensi mendalam di bawah secara *on-demand* (*progressive disclosure*) sesuai jenis proyek yang sedang dikerjakan.

---

## 1. Progressive Disclosure Routing (Baca Hanya yang Dibutuhkan)

| Jenis Proyek / Pertanyaan | Buka Referensi Ini |
| :--- | :--- |
| **Clip Content Reward, Bounty Klip, Video Campaign CPM/RPM, TikTok/Reels/Shorts Monetization** | [`references/cpm-campaign-reward-blueprint.md`](./references/cpm-campaign-reward-blueprint.md) |
| **SaaS Subscription/Credits, E-Commerce/POS AOV, B2B Operasional Revenue Protection (`adminShuttleV3`), White-Label & Agency ROI** | [`references/saas-ecommerce-b2b-monetization.md`](./references/saas-ecommerce-b2b-monetization.md) |
| **Hitung CPM target views, estimasi payout, margin SaaS, break-even, atau skor prioritas fitur secara deterministik** | Jalankan `python -B skills/commercial-value-strategist/scripts/value_calc.py` |

---

## 2. Alur Kerja Standar (Commercial Value Audit)

Setiap kali merancang atau mengevaluasi fitur/menu baru (di luar revisi mikro), ikuti 4 langkah ringkas:

1. **Identifikasi Arketipe Mesin Uang**:
   - `CPM_CAMPAIGN` (*Clip Content Reward*, konten monetisasi views/bounty).
   - `SAAS_RECURRING` (langganan, kredit pemakaian, tier Free/Pro/Team).
   - `COMMERCE_POS` (checkout, AOV, bundel, repeat order).
   - `B2B_PROTECTION` (cegah kebocoran omzet, percepat operasional, siap *white-label*).
   - `AGENCY_DELIVERABLE` (demo 60 detik meyakinkan klien, retainer).
2. **Petakan Jalur Uang (*Money Path*)**:
   - Format 1 baris: `Fitur/Menu -> Perilaku atau Output Terukur -> Uang Masuk / Omzet Terselamatkan`.
3. **Audit Celah Gagal Cair (*Monetization Blindspot*)**:
   - Cari 1-2 celah yang bikin fitur keren secara teknis tetapi **gagal jadi uang** (misal klip bagus namun gagal lolos kurasi brief CPM; atau fitur AI boros biaya API sehingga rugi per pelanggan).
4. **Pisahkan `[CORE FLOW]` vs `[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]`**:
   - Pengaman nilai jual inti (misal validator brief pada export klip) masuk `[CORE FLOW]`.
   - Ide ekspansi monetisasi baru (misal sistem afiliasi/referral atau paket Pro tambahan) wajib ditaruh di `[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]` dengan analisis dampak agar bebas *scope creep*.

---

## 3. CLI Kalkulator Deterministik (`scripts/value_calc.py`)

Zero-dependency (Python 3 stdlib). Selalu jalankan dengan `python -B` agar bebas `__pycache__/`.

### A. Kalkulator Clip Content Reward & CPM Payout (`cpm`)
Gunakan untuk menghitung berapa total *views* dan rata-rata *views* per klip yang dibutuhkan untuk mencapai target bayaran campaign, atau menghitung laba bersih dari proyeksi *views* nyata:

```bash
# Mode 1: Hitung target views dari target klaim payout ($500 pada CPM $2.5, 20 klip, biaya produksi $1.5/klip, fee platform 10%)
python -B skills/commercial-value-strategist/scripts/value_calc.py cpm \
  --cpm 2.5 --target-payout 500 --clips 20 --cost-per-clip 1.5 --platform-fee-pct 10

# Mode 2: Hitung payout bersih dari views aktual (350.000 views pada CPM $3.0)
python -B skills/commercial-value-strategist/scripts/value_calc.py cpm \
  --cpm 3.0 --views 350000 --clips 15 --cost-per-clip 2.0 --platform-fee-pct 10 --json
```

### B. Kalkulator Margin & Break-Even SaaS (`saas`)
Gunakan sebelum menetapkan harga paket atau membuka fitur AI/video/3D berbiaya server:

```bash
python -B skills/commercial-value-strategist/scripts/value_calc.py saas \
  --price 19 --api-cost 4.5 --fixed-cost 120 --users 50 --payment-fee-pct 3.5
```

### C. Skor Prioritas Fitur Berdasarkan Nilai Jual (`score`)
Gunakan saat memilih fitur mana yang paling layak dikerjakan lebih dulu (skala `1-5`):

```bash
python -B skills/commercial-value-strategist/scripts/value_calc.py score \
  --feature "Brief Compliance & 3s Hook Gate" \
  --revenue 5 --conversion 5 --differentiation 4 --effort 2
```

---

## 4. Zero-Overlap Routing dengan Skill Hub Lain

| Kebutuhan | Gunakan Skill Ini (Jangan Duplikasi) |
| :--- | :--- |
| Menulis PRD lengkap, user stories, sprint roadmap | `skills/pm/SKILL.md` |
| Strategi reel, 26 formula hook, lint caption, audit profil Instagram | `skills/instagram-agent/SKILL.md` |
| Eksekusi produksi video/klip, potong hening, render MP4, SFX/TTS | `herk-edit-kit`, `hyperframes`, `ffmpeg-skill`, `earshot`, `voxcpm`, `motionmaxxing`, `hypit` |
| Penjelasan 4-Pilar belajar, literasi Crypto/Forex, & Global Learning Vault | `skills/cognitive-mentor/SKILL.md` |
| Audit keamanan, privasi, & pencegahan kebocoran secret | `skills/defensive-security-review/SKILL.md` |
| Strategi **Nilai Jual, Jalur Uang, Kepatuhan Payout CPM, Unit Economics & Prioritas ROI Fitur** | **`skills/commercial-value-strategist/SKILL.md` (Skill ini)** |

---

## 5. Pagar Mutlak (Anti-Slop & Etika Komersial)

1. **Zero Angka Fiktif (R-17)**: Jangan pernah menjanjikan views, CPM, atau laba pasti. Semua hasil simulasi dari `value_calc.py` adalah **model matematis berbasis input asumsi pengguna**.
2. **Dilarang Merusak UX Operasional**: Pada aplikasi internal staf (seperti `adminShuttleV3`), nilai jualnya adalah **proteksi omzet, efisiensi waktu, dan kesiapan white-label**, bukan paywall/iklan di layar kerja staf.
3. **Kepatuhan Platform & Hak Cipta**: Pada proyek *Clip Content Reward*, selalu tekankan kepatuhan aturan platform (TikTok/Reels/Shorts), izin konten/musik, dan syarat resmi brief campaign agar akun dan pembayaran tetap aman jangka panjang.
