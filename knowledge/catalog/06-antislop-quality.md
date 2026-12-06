# Katalog Klaster 06: Anti-Slop Quality Filter & UI Makeover (7 Skill)

Katalog lengkap 7 skill filter kualitas anti-AI-slop, aksesibilitas WCAG AA, reflow responsif mobile, higienitas komentar kode, dan redline UI makeover.

---

## Matriks Keputusan Cepat (Quality Gate Routing)

| Kebutuhan Kualitas | Pilih Skill Ini |
| :--- | :--- |
| **Filter inti 38 aturan mutlak + Liveliness Toolkit + Delivery Gate 4-Blok** | `antislop` (selalu jadi dasar) |
| **Audit visual UI (warna, glow dose cap, layout, motion)** | `antislop-ui` |
| **Poles total layar AI/vibecoded agar berkarakter produk (9-pass redline)** | `unslop` (melengkapi `antislop`) |
| **Audit teks/headline/CTA bebas buzzword AI & 0 em dash** | `antislop-copywriting` |
| **Cek kontras matematis WCAG AA (`contrast-check.py`), keyboard & focus** | `antislop-human` |
| **Audit grid responsif ponsel, 0 overflow horizontal, tap target >= 44px** | `antislop-layoutmobile` |
| **Bersihkan komentar AI generik tanpa mengubah logika kode** | `antislop-code` |

---

## Daftar Lengkap 7 Skill

- `antislop`: Core filter dengan 38 aturan mutlak (R-01..R-38), Liveliness Toolkit (dials ENERGY/RHYTHM/MOTION), dan Mandatory Delivery Gate 4-Blok.
- `antislop-code`: Higienitas komentar kode: menghapus komentar AI-slop redundan dan mempertahankan komentar fungsional bernilai tanpa menyentuh logika kode.
- `antislop-copywriting`: Filter copywriting dan prosa: eliminasi buzzwords AI, larangan mutlak em dash (R-02), nada manusiawi, dan CTA spesifik.
- `antislop-human`: Aksesibilitas WCAG AA untuk manusia nyata: skrip pemeriksa kontras matematis `contrast-check.py`, navigasi keyboard Tab/Enter/Escape, focus ring, dan state antarmuka lengkap.
- `antislop-layoutmobile`: Layout responsif lintas ukuran layar dari ponsel ke desktop: grid reflow, eliminasi kebocoran overflow horizontal (R-03), dan tap target >= 44px.
- `antislop-ui`: Filter visual dan antarmuka: Purpose-Gate R-01..R-22, dose caps glow/glassmorphism, warna, tipografi, dan eliminasi bento grid seragam.
- `unslop`: Redline UI makeover 9-pass karya Damir Sokolovsky (`@heydamir`, CC BY 4.0) untuk memoles layar AI/vibecoded menjadi antarmuka berkarakter produk (audit Heavy/Light/No Slop, arah 5-baris, urutan Spacing -> Color -> Icons -> Copy -> Type -> Layout -> Details -> Visuals -> Motion, aturan RTL Arab/Ibrani, `scripts/snapshot.mjs` untuk snapshot situs live via URL, serta `scripts/story.mjs` untuk merender video morphing redline <10 detik; melengkapi filter `antislop`).
