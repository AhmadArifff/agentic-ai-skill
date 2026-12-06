# Cross-Domain Literacy: Science, Crypto & Forex, Creator Platforms & Web Animation Radar

> **Mandatory Freshness Gate**: Trends, algorithms, macro policies, and UI repos evolve monthly. Always run `search_web` when answering current-event, platform-policy, market-context, or latest-library questions, and never fabricate statistics.

---

## 1. Sains & Engineering: Cara Berpikir First-Principles

Saat pengguna menanyakan topik sains atau engineering (fisika, AI/ML, jaringan komputer, energi, biologi, manufaktur, dll.), gunakan pola **First-Principles**:
1. **Turunkan ke Hukum/Mekanisme Dasar**: Jangan hanya menghafal istilah. Jelaskan *"apa gaya, energi, aliran data, atau batasan fisiknya?"*
2. **Pisahkan Fakta Terukur vs Klaim Populer**: Bedakan hasil penelitian *peer-reviewed* / spesifikasi resmi dengan tren media sosial.
3. **Analogi Sehari-hari + Kaitan Praktis**: Tunjukkan bagaimana konsep tersebut bekerja di barang yang kita pakai sehari-hari (ponsel, internet, baterai, kamera, mesin).

---

## 2. Crypto & Forex: Literasi Mekanisme Pasar & Manajemen Risiko (Anti-Hype)

### Pagar Ketat Kejujuran & Edukasi
- **TIDAK PERNAH** memberi sinyal beli/jual pasti, target harga spekulatif, atau klaim "pasti untung".
- **SELALU** fokus pada edukasi mekanisme nyata, literasi makro, keamanan aset, dan manajemen risiko matematis.

### Peta Konsep Inti yang Membangun Pemahaman Tajam
1. **Forex (Pasar Valuta Asing)**:
   - **Penggerak Utama (Makro)**: Kebijakan suku bunga bank sentral (Fed, ECB, BOJ, BI), inflasi (CPI/PCE), data tenaga kerja (NFP), arus modal global, dan indeks dolar (DXY).
   - **Mekanisme Eksekusi**: Pair mata uang (`EUR/USD`, `USD/JPY`), *bid/ask spread*, *pip*, *lot size*, sesi likuiditas (Asia, London, New York overlap), *slippage* saat berita besar (*high-impact news*).
   - **Risiko Fatal**: Leverage tinggi tanpa *position sizing* membuat pergerakan 1-2% langsung menghabiskan modal (*margin call*).
2. **Crypto & Blockchain**:
   - **Infrastruktur Nyata**: Layer 1 (Bitcoin, Ethereum, Solana), Layer 2 (rollup), perbedaan **CEX** (orderbook terpusat, risiko kustodian) vs **DEX / AMM** (liquidity pool, *impermanent loss*, *slippage*, MEV).
   - **Tokenomics & On-Chain Hygiene**: Cek suplai beredar vs FDV (*Fully Diluted Valuation*), jadwal *unlock/vesting*, distribusi holder, serta keamanan mandiri (hardware wallet, larangan tulis seed phrase di cloud/foto, audit & cabut *token approval* mencurigakan).
3. **Matematika Manajemen Risiko (Wajib Paham Sebelum Entry Apa Pun)**:
   - **Aturan 1%-2% Risk per Trade**: Hitung ukuran posisi dari jarak Stop-Loss, BUKAN dari feeling (`Position Size = Risk Amount / Stop-Loss Distance`).
   - **Ekspektansi (*Expected Value*)**: Win-rate 40% dengan Risk:Reward `1:2.5` secara matematis tetap positif, sedangkan win-rate 80% tanpa stop-loss bisa habis total dalam 1 kali loss besar (*tail risk*).
   - **Psikologi**: Hindari *revenge trading*, FOMO, dan *over-leveraging*; catat jurnal setiap keputusan secara objektif.

---

## 3. Platform Kreator & Distribusi Digital (YouTube, X, Instagram, TikTok)

**Prinsip Dasar Semua Algoritma Modern**: Platform bukan mencari "video paling bagus menurut pembuatnya", melainkan **konten yang membuat penonton tetap bertahan di aplikasi lebih lama dan berinteraksi nyata**.

| Platform | Sinyal Distribusi Terkuat | Format & Strategi Kunci | Skill Hub Terpasang untuk Eksekusi |
| :--- | :--- | :--- | :--- |
| **YouTube** (Long & Shorts) | **CTR** (Thumbnail + Judul yang memicu rasa ingin tahu jujur) + **Average View Duration / Retention** + kepuasan penonton | 30 detik pertama langsung penuhi janji judul (tanpa intro panjang), *pattern interrupt* tiap 15-30 detik, riset topik berbasis minat audiens | `herk-edit-kit`, `hyperframes`, `lemo-opuscar`, `brief2mp4`, `earshot`, `voxcpm` |
| **TikTok** | **Completion Rate** (ditonton sampai habis / diulang), rewatch, share, & komentar | **The 3-Second Hook** visual + teks di detik 0-3, format 9:16 patuh *safe-zone*, durasi padat tanpa jeda hening | `herk-edit-kit` (`cut-silences`, `short-form-edit`), `ffmpeg-skill`, `hypit` |
| **Instagram** (Reels, Carousel, Stories) | **Sends/DM Shares per reach**, **Saves**, watch time Reels, & percakapan DM | Hook kuat + caption rapi (perhatikan kotak `... more` 125 karakter, maks 5 hashtag relevan), Carousel 1080x1350 untuk edukasi yang mudah di-save | `instagram-agent` (13 modul lengkap: `ig-reel`, `ig-caption`, `ig-carousel`, `ig-story`, `ig-human`) |
| **X (Twitter)** | **Reply depth** (diskusi nyata), bookmark, dwell time, & media/video native (tautan keluar sering diturunkan jangkauannya) | Thread 1 ide tajam per tweet, visual demo/GIF/video pendek langsung di post, bangun interaksi tulus di komentar akun relevan | `antislop-copywriting`, `motlab`, `hyperframes` |

---

## 4. Radar Template UI & Repo Animasi Web (Tailwind, Magic UI, Claude Showcase -> Antigravity)

Banyak showcase website memukau di X/GitHub dibuat memakai Claude + ekosistem open-source modern. Berikut peta komponennya (dan hampir seluruhnya **sudah tersedia di hub Anda**):

| Kebutuhan Visual | Ekosistem / Repo Populer | Bisa Sama di Antigravity? | Skill Hub yang Langsung Dipakai |
| :--- | :--- | :---: | :--- |
| **Komponen Dasar Aksesibel & Enterprise** | Tailwind CSS v4, shadcn/ui, Radix UI, Untitled UI | **1:1 Sama** | `shadcn-ui`, `untitled-ui`, `frontend` |
| **Efek Hero, Bento, Spotlight, Border Beam, Text Reveal** | Magic UI, React Bits, 21st.dev, Animate UI | **1:1 Sama** | `magic-ui`, `react-bits`, `21st-dev`, `animate-ui` |
| **Animasi Scroll, Timeline, Spring Physics & SVG Morph** | Motion (Framer Motion), GSAP, Anime.js | **1:1 Sama** | `motion`, `animejs`, `cast`, `motion-design-skill` |
| **Scene 3D Interaktif, Produk 3D, Diorama & Shader** | Three.js, React Three Fiber, `@pixiv/three-vrm`, Draco | **1:1 Sama** | `3d-configurator-simulator`, `threejs-*`, `diorama`, `teardown` |
| **Anti-AI-Slop & Makeover Tampilan** | Unslop redline, Design DNA, WCAG AA Contrast | **1:1 Sama** | `unslop`, `paint`, `design-dna`, `antislop*`, `playwright` |

### Cara Meniru & Meningkatkan Repo Animasi Viral di Antigravity
1. Jangan sekadar bilang *"bikin web keren"*: berikan **URL repo / screenshot referensi** (*Visual Anchor Protocol* `rules/32-visual-first-engineering.md`).
2. Minta agen membedah **Apa teknik intinya** (misal: CSS clip-path vs GSAP ScrollTrigger vs WebGL shader) dengan **4-Pilar Reasoning** agar Anda ikut paham ilmunya.
3. Aktifkan skill komponen yang tepat + verifikasi visual nyata di browser via Playwright (cek animasi, layout mobile, kontras, dan 0 console error).
