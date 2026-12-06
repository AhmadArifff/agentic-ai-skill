# DevOps, VPS, Docker, Cloudflare & Architecture Mental Models

> **Freshness Protocol**: Before writing version-sensitive Dockerfile bases, Ubuntu LTS commands, Cloudflare CLI (`wrangler`/`cloudflared`) flags, or reverse proxy configs, verify current official docs via `search_web`.

---

## 1. VPS Setup & Security Hardening (Mental Model: "Gedung Kantor Pribadi")

**Analogi**: VPS (*Virtual Private Server*) seperti menyewa satu ruangan gedung kosong lengkap dengan listrik & internet. Anda bebas mengatur isinya, tetapi **Anda sendiri yang wajib mengunci pintu dan memasang satpam**.

### Urutan Setup VPS Aman (Checklist Standar Modern)
1. **Login & Kunci SSH**:
   - Buat user non-root (`adduser deploy` + `usermod -aG sudo deploy`).
   - Pakai kunci **SSH Ed25519** (`ssh-keygen -t ed25519`), salin public key ke `~/.ssh/authorized_keys`.
   - Matikan login password & root login di `/etc/ssh/sshd_config` (`PermitRootLogin no`, `PasswordAuthentication no`) setelah uji login key berhasil di terminal kedua!
2. **Firewall Minimalis (UFW)**:
   - Tutup semua port masuk secara default (`ufw default deny incoming`), buka hanya yang benar-benar perlu (SSH + 80/443 jika direct, atau **bahkan 0 port HTTP masuk** jika memakai Cloudflare Tunnel!).
   - Aktifkan `unattended-upgrades` untuk patch keamanan OS otomatis dan `fail2ban` untuk blokir brute-force SSH.
3. **Reverse Proxy & HTTPS Otomatis**:
   - **Caddy** (paling ringkas: otomatis urus sertifikat SSL Let's Encrypt & HTTP/3 dalam 4 baris `Caddyfile`) atau **Nginx** (standar industri untuk kustomisasi lanjutan).
   - **Kenapa pakai Reverse Proxy?** Agar banyak aplikasi (`:3000`, `:4000`, `:8000`) di 1 VPS bisa melayani domain berbeda (`app.domain.com`, `api.domain.com`) dengan HTTPS rapi tanpa user mengetik nomor port.
4. **Backup & Monitoring**:
   - Selalu siapkan backup otomatis harian ke storage terpisah (Cloudflare R2 / S3 / Supabase) dan cek disk/RAM (`df -h`, `free -h`, `docker stats`).

---

## 2. Docker & Docker Compose (Mental Model: "Kontainer Kapal Kargo")

**Masalah yang Dipecahkan**: *"Di laptop saya jalan, kok di VPS error?"* (beda versi Node, Python, FFmpeg, atau library OS).

**4 Istilah Inti yang Wajib Diingat**:
| Istilah | Analogi Nyata | Arti Teknis |
| :--- | :--- | :--- |
| **`Dockerfile`** | Resep masakan | Daftar instruksi cara merakit aplikasi & dependensinya |
| **Image** | Cetakan / paket beku siap kirim | Snapshot read-only hasil build `Dockerfile` |
| **Container** | Kotak kargo yang sedang beroperasi | Proses aplikasi hidup yang berjalan dari sebuah Image |
| **Volume** | Brankas penyimpanan permanen | Data yang **tidak hilang** saat container di-restart/rebuild (wajib untuk database & file upload!) |

### Best Practices Docker Modern (Anti-Bengkak & Aman)
1. **Multi-Stage Build**: Stage 1 (`builder`) meng-compile TypeScript/Next.js; Stage 2 (`runner`) hanya menyalin hasil build final -> ukuran image turun drastis (sering dari >1 GB jadi ~120-200 MB).
2. **Non-Root User**: Jalankan container sebagai user non-root (`USER node` / `USER appuser`) agar celah aplikasi tidak langsung menguasai root container.
3. **`.dockerignore` Wajib Ada**: Abaikan `node_modules`, `.git`, `.next`, `.env` agar rahasia tidak pernah ikut masuk ke layer image!
4. **Docker Compose**: Kelola multi-container (`web` + `api` + `redis` + `postgres` + `caddy`) dalam 1 file `compose.yaml` dengan network internal terisolasi (database tidak perlu terekspos ke port publik host!).

---

## 3. Cloudflare Ecosystem (Mental Model: "Gerbang Tol + Gudang Dekat Pembeli + Satpam DDoS")

Cloudflare duduk di antara pengunjung dan server Anda. Fitur-fitur paling bergunanya untuk developer solo/SaaS:

1. **DNS + Orange Cloud Proxy + SSL (`Full (Strict)`)**:
   - Menyembunyikan IP asli VPS, memberi proteksi DDoS dasar gratis, dan caching aset statis di edge seluruh dunia.
   - Selalu pilih mode **SSL `Full (Strict)`** (bukan `Flexible`!) agar trafik antara Cloudflare <-> VPS juga terenkripsi penuh.
2. **Cloudflare Tunnel (`cloudflared`)**:
   - VPS membuka koneksi *outbound* terenkripsi ke Cloudflare. Hasilnya: **tidak perlu membuka port 80/443 publik di firewall VPS**, tidak perlu ribet IP dinamis, dan bisa mempublikasikan layanan lokal/VPS dengan aman.
   - Cocok dipasangkan dengan **Cloudflare Access (Zero Trust)** untuk melindungi panel admin/staging dengan login email/OTP sebelum trafik menyentuh server Anda!
3. **Cloudflare R2 (Object Storage)**:
   - Penyimpanan file kompatibel S3 dengan **$0 egress fee (gratis biaya bandwidth keluar)** -> sangat hemat untuk file video, gambar besar, aset 3D `.glb`/`.vrm`, atau backup database berskala besar.
   - Bandingkan jujur dengan **Supabase Storage**: pakai Supabase Storage bila butuh integrasi RLS langsung per user/org Postgres; pakai Cloudflare R2 bila fokus distribusi file publik raksasa dengan egress nol.
4. **Cloudflare Workers & Pages**:
   - Menjalankan kode ringan di edge (dekat pengguna) untuk API proxy, redirect, webhook ringan, atau frontend statis/SSR dengan cold-start super cepat.
5. **WAF & Rate Limiting**:
   - Blokir bot spam, batasi request login/API (`/api/auth/*`) langsung di edge sebelum membebani CPU VPS Anda.

---

## 4. Microservice vs Modular Monolith (Kapan Benar-Benar Butuh Microservice?)

**Kesalahan Paling Sering Developer Pemula-Menengah**: Langsung memecah proyek kecil menjadi 8 microservice terpisah -> hasilnya lambat didevelop, susah debug, biaya server membengkak, dan penuh bug jaringan!

**Analogi**:
- **Modular Monolith**: Satu gedung kantor rapi dengan divisi terpisah di tiap ruangan (`auth/`, `billing/`, `orders/`, `storage/`). Komunikasi antar divisi instan (panggilan fungsi di memori) dan hanya perlu 1 pintu deploy.
- **Microservice**: 8 gedung kantor berbeda di kota berbeda; setiap bicara harus kirim kurir lewat jalan tol (HTTP/gRPC/Message Queue), harus urus macet, retry, dan transaksi terdistribusi.

### Aturan Praktis Pemilihan Arsitektur
| Kondisi Proyek | Pilihan Terbaik | Alasan |
| :--- | :--- | :--- |
| Solo developer / tim kecil (1-10 orang), MVP SaaS, CRM, e-commerce, admin panel | **Modular Monolith** (1 repo, modul domain rapi, 1 database ACID) | Deploy cepat, debugging mudah, transaksi database konsisten, biaya server minimal |
| Ada beban kerja spesifik yang sangat berbeda (misal: **worker render video FFmpeg/Playwright**, **model AI GPU**, atau **scraping browser**) | **Monolith + Background Worker Terpisah** (dihubungkan via Queue seperti **Redis / BullMQ** atau **Supabase `pgmq`**) | Mengisolasi proses berat agar web utama tidak hang tanpa kerumitan full microservice |
| Tim besar (30+ engineer), batas domain legal/compliance ketat, atau 1 komponen butuh skala 100x independen | **Selective Microservices** (pecah hanya layanan yang benar-benar jadi bottleneck, kunci **Contract-First JSON/OpenAPI**!) | Skala & deploy tim terpisah baru sepadan dengan biaya operasional jaringan |
