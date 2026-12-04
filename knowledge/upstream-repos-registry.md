# Upstream GitHub & Open-Source Skills Registry

Dokumen ini adalah **daftar induk permanen** seluruh **40 skill eksternal (dari 82 total skill)** di Master Hub `agentic AI`. Tujuannya agar alamat repositori GitHub resmi, lisensi, mode penyimpanan lokal, dan perintah `git clone` / instalasi penuhnya **tidak pernah hilang** meskipun folder clone sementara di `scratch/` dibersihkan demi menjaga repositori hub tetap ramping.

> **Ringkasan Komposisi 82 Skill Hub**:
> - **7 skill Hybrid (`~/`)**: Full `git clone` aktif sudah tersimpan di `C:\Users\ASUS\` (`~/`) + paket ringan di `skills/<nama>/`.
> - **25 skill Full Embedded (`skills/`)**: Skrip, modul, dan template inti sudah disalin utuh ke `skills/<nama>/` (tetap bisa di-clone penuh dari GitHub jika butuh contoh/runtime tambahan di proyek tertentu).
> - **8 skill On-Demand (`skills/` ringan)**: Hanya menyimpan `SKILL.md`, referensi, dan helper CLI di `skills/<nama>/`; clone/install engine penuh dilakukan langsung pada proyek target yang membutuhkannya.
> - **42 skill Bawaan & Katalog Library Hub**: Bukan repo `git clone` terpisah (10 `threejs-*`, 9 UI/motion library guides, 6 `antislop*`, 4 `_jutsu`/`paint`/`cast`/`design-dna`, 13 core engineering/governance/QA/ML/3D).

---

## 1. Hybrid Skills: Full `git clone` Aktif Tersimpan di `~/` (7 Skill)

Folder di bawah sudah memiliki `.git` aktif di `C:\Users\ASUS\` (`~/`). Untuk memperbarui atau menyalin ke proyek target, jalankan `git -C ~/<folder> pull` atau clone langsung dari URL resmi:

| # | Skill | Repositori GitHub Resmi | Lisensi | Lokasi Clone Lokal | Perintah Clone / Pakai Ulang |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `code-animation-prompts` | `https://github.com/XiaoyeCodes/code-animation-prompts` | Free Share / Upstream Notice | `~/code-animation-prompts` | `git clone https://github.com/XiaoyeCodes/code-animation-prompts.git` |
| 2 | `habblaud` | `https://github.com/marmottajr/habblaud` | MIT | `~/habblaud` | `git clone https://github.com/marmottajr/habblaud.git` |
| 3 | `logo-design` | `https://github.com/kaankiziltug/logo-design-skill` | MIT | `~/logo-design-skill` | `git clone https://github.com/kaankiziltug/logo-design-skill.git` |
| 4 | `pixelfx` | `https://github.com/patch-gg/pixelfx` | MIT | `~/pixelfx` | `git clone https://github.com/patch-gg/pixelfx.git` |
| 5 | `posewear` | `https://github.com/atuizz/posewear` | MIT (code) | `~/posewear` | `git clone https://github.com/atuizz/posewear.git` |
| 6 | `showtime` | `https://github.com/FavioVazquez/showtime` | MIT | `~/showtime` | `git clone https://github.com/FavioVazquez/showtime.git` |
| 7 | `video-shotcraft` | `https://github.com/Vincentwei1021/video-shotcraft` | Apache-2.0 (Remotion license separate) | `~/video-shotcraft` | `git clone https://github.com/Vincentwei1021/video-shotcraft.git` |

---

## 2. Full Embedded Skills di `skills/<nama>/` (25 Skill)

Skrip dan modul intinya sudah tersedia lengkap di dalam `skills/<nama>/`. Gunakan perintah clone di kolom kanan jika ingin mengambil seluruh riwayat commit, contoh demo, atau aplikasi sumber lengkap dari upstream:

| # | Skill | Repositori GitHub Resmi | Lisensi | Path Lokal | Perintah Clone / Install Penuh |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 8 | `archify` | `https://github.com/tt-a1i/archify` | Apache-2.0 | `skills/archify/` | `git clone https://github.com/tt-a1i/archify.git` |
| 9 | `brief2mp4` | `https://github.com/qualixar/brief2mp4` | MIT | `skills/brief2mp4/` | `git clone https://github.com/qualixar/brief2mp4.git` |
| 10 | `diorama` | `https://github.com/sloemo01/diorama` | MIT | `skills/diorama/` | `git clone https://github.com/sloemo01/diorama.git` / `npx @sloemo/diorama` |
| 11 | `ffmpeg-skill` | `https://github.com/kajisho5/ffmpeg-skill` | MIT | `skills/ffmpeg-skill/` | `git clone https://github.com/kajisho5/ffmpeg-skill.git` |
| 12 | `graphify` | `https://github.com/Graphify-Labs/graphify` | Apache-2.0 | `skills/graphify/` | `git clone https://github.com/Graphify-Labs/graphify.git` / `pip install graphifyy` |
| 13 | `herk-edit-kit` | `https://github.com/nateherkai/herk-edit-kit` | See Upstream Repo | `skills/herk-edit-kit/` | `git clone https://github.com/nateherkai/herk-edit-kit.git` |
| 14 | `hyperframes` | `https://github.com/heygen-com/hyperframes` | Apache-2.0 | `skills/hyperframes/` | `git clone https://github.com/heygen-com/hyperframes.git` / `npx hyperframes` |
| 15 | `hypit` | `https://github.com/hypit-ai/hypit` | Modified Apache-2.0 | `skills/hypit/` | `git clone https://github.com/hypit-ai/hypit.git` / `npx @hypit/hypit` |
| 16 | `instagram-agent` | `https://github.com/Jakeschincariol/instagram-agent-skill` | MIT | `skills/instagram-agent/` | `git clone https://github.com/Jakeschincariol/instagram-agent-skill.git` |
| 17 | `make-an-anime` | `https://github.com/makevoid/claude-make-an-anime` | MIT | `skills/make-an-anime/` | `git clone https://github.com/makevoid/claude-make-an-anime.git` |
| 18 | `motion-video-production` | `https://github.com/unclejobs-ai/motion-video-skill` | MIT (Remotion license separate) | `skills/motion-video-production/` | `git clone https://github.com/unclejobs-ai/motion-video-skill.git` |
| 19 | `motionmaxxing` | `https://github.com/Tejashmakwana/motionmaxxing` | Apache-2.0 | `skills/motionmaxxing/` | `git clone https://github.com/Tejashmakwana/motionmaxxing.git` |
| 20 | `motlab` | `https://github.com/staryone/motlab` | See Upstream Repo | `skills/motlab/` | `git clone https://github.com/staryone/motlab.git` |
| 21 | `motlab-assets` | `https://github.com/staryone/motlab` | See Upstream Repo | `skills/motlab-assets/` | `git clone https://github.com/staryone/motlab.git` |
| 22 | `ohmygame-studio` | `https://github.com/WhiteTowerAI/ohmygame` | Apache-2.0 | `skills/ohmygame-studio/` | `git clone https://github.com/WhiteTowerAI/ohmygame.git` |
| 23 | `openmotion` | `https://github.com/nexu-io/openmotion` | Apache-2.0 | `skills/openmotion/` | `git clone https://github.com/nexu-io/openmotion.git` |
| 24 | `rea-video` | `https://github.com/JuneYaooo/rea-video` | Apache-2.0 | `skills/rea-video/` | `git clone https://github.com/JuneYaooo/rea-video.git` |
| 25 | `reelmimic` | `https://github.com/edenfunf/reelmimic` | MIT | `skills/reelmimic/` | `git clone https://github.com/edenfunf/reelmimic.git` |
| 26 | `remocn` | `https://github.com/Remocn/remocn` | MIT (Remotion license separate) | `skills/remocn/` | `git clone https://github.com/Remocn/remocn.git` / `npx shadcn@latest add @remocn/<name>` |
| 27 | `shot-director` | `https://github.com/AustinZ21/cinematic-skills` | MIT | `skills/shot-director/` | `git clone https://github.com/AustinZ21/cinematic-skills.git` |
| 28 | `stack-diagram` | `https://github.com/caru-ini/stack-diagram` | MIT | `skills/stack-diagram/` | `git clone https://github.com/caru-ini/stack-diagram.git` |
| 29 | `still-to-film` | `https://github.com/AustinZ21/cinematic-skills` | MIT | `skills/still-to-film/` | `git clone https://github.com/AustinZ21/cinematic-skills.git` |
| 30 | `teardown` | `https://github.com/elvarofficial/teardown` | MIT | `skills/teardown/` | `git clone https://github.com/elvarofficial/teardown.git` |
| 31 | `unslop` | `https://github.com/heydamir/unslop` | CC BY 4.0 | `skills/unslop/` | `git clone https://github.com/heydamir/unslop.git` |
| 32 | `webbrain` | `https://github.com/webbrain-one/webbrain` | Upstream License Notice | `skills/webbrain/` | `git clone https://github.com/webbrain-one/webbrain.git` / `npx @webbrain/mcp-server` |

---

## 3. Lightweight / On-Demand Skills (8 Skill)

Engine atau model AI berukuran besar (GB-an) maupun toolkit CLI/MCP yang sengaja tidak di-clone permanen ke hub agar penyimpanan lokal tetap bersih. Jalankan perintah clone/install langsung di mesin/proyek target saat dibutuhkan:

| # | Skill | Repositori GitHub Resmi | Lisensi | Path Lokal | Perintah Clone / Install On-Demand |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 33 | `audio8-tts` | `https://github.com/Edge0-AI/Audio8_TTS` | Apache-2.0 (`0.6B`) / Community (`0.1B`) | `skills/audio8-tts/` | `git clone https://github.com/Edge0-AI/Audio8_TTS.git` |
| 34 | `clipy` | `https://github.com/clipy-recorder/clipy` | Apache-2.0 | `skills/clipy/` | `git clone https://github.com/clipy-recorder/clipy.git` / `npm i -g @clipy/cli` |
| 35 | `comfyui` | `https://github.com/Comfy-Org/ComfyUI` | GPL-3.0 (separate core) | `skills/comfyui/` | `git clone https://github.com/Comfy-Org/ComfyUI.git` |
| 36 | `database-architect` | `https://github.com/supabase/agent-skills` + `https://github.com/planetscale/database-skills` | MIT (distilled + hub rules) | `skills/database-architect/` | `git clone https://github.com/planetscale/database-skills.git` |
| 37 | `edge0` | `https://github.com/Edge0-AI/Edge0` | Apache-2.0 + MIT (`strata`) | `skills/edge0/` | `git clone https://github.com/Edge0-AI/Edge0.git` |
| 38 | `mocha` | `https://github.com/Orange-3DV-Team/MoCha` | Upstream Research License | `skills/mocha/` | `git clone https://github.com/Orange-3DV-Team/MoCha.git` |
| 39 | `supabase` | `https://github.com/supabase/agent-skills` | MIT | `skills/supabase/` | `git clone https://github.com/supabase/agent-skills.git` / `npx supabase` |
| 40 | `voxcpm` | `https://github.com/OpenBMB/VoxCPM` | Apache-2.0 | `skills/voxcpm/` | `git clone https://github.com/OpenBMB/VoxCPM.git` / `pip install voxcpm` |

---

## 4. Aturan Pemeliharaan Registri

1. Setiap kali menambahkan skill baru dari GitHub via `workflows/add-new-skill.md`, **wajib menambahkan 1 baris baru** ke dokumen ini sebelum menjalankan `node scripts/sync-global-and-spoke.js`.
2. Catatan lisensi di atas wajib diperhatikan bila nanti mengemas skill tertentu menjadi layanan komersial/SaaS (terutama komponen berlisensi **GPL-3.0** seperti `ComfyUI`, lisensi komersial terpisah seperti **Remotion** untuk tim 4+ orang, **CC BY 4.0** atribusi wajib seperti `unslop`, dan **Research License** seperti `MoCha`).
