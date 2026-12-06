# Personal Learning Vault Template (Global Anti-Forgetfulness Format)

Vault pribadi aktif Anda disimpan secara **global lintas semua proyek** di:
- `~/.gemini/config/learning-vault.md` (tidak mengotori repositori Git proyek klien maupun sub-proyek).

Kelola vault tersebut menggunakan helper zero-dependency:
```powershell
python -B ~/.gemini/config/skills/cognitive-mentor/scripts/learning_vault.py init
python -B ~/.gemini/config/skills/cognitive-mentor/scripts/learning_vault.py list
python -B ~/.gemini/config/skills/cognitive-mentor/scripts/learning_vault.py search "docker"
python -B ~/.gemini/config/skills/cognitive-mentor/scripts/learning_vault.py review --limit 5
```

## Contoh Format 1 Entri 4-Pilar + Inti Ingatan

```markdown
## [2026-12-06] [devops] Cloudflare Tunnel vs Membuka Port VPS
- **Tags**: `cloudflare`, `vps`, `security`
- **Apa Masalahnya**: Membuka port HTTP/HTTPS langsung di VPS membuat IP asli server terekspos dan mudah diserang bot scanner.
- **Kenapa**: Cloudflare Tunnel memakai koneksi keluar terenkripsi dari VPS ke edge Cloudflare sehingga port masuk di firewall bisa ditutup total.
- **Bagaimana**: Pasang `cloudflared` di VPS -> hubungkan token tunnel dari Cloudflare Zero Trust -> arahkan subdomain ke `http://localhost:3000`.
- **Analogi**: Seperti satpam yang menjemput tamu langsung di gerbang luar kompleks daripada membuka semua pintu belakang gedung kantor.
- **Solusi**: Jalankan `cloudflared` sebagai service systemd dan tutup port 80/443 di UFW.
- **Inti Ingatan**:
  - IP asli VPS tetap tersembunyi dari publik.
  - Tidak perlu buka port 80/443 di firewall VPS.
  - Bisa digabung Cloudflare Access untuk proteksi halaman admin/staging.
```
