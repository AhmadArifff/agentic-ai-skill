const fs = require('fs');
const path = require('path');

const repoRoot = path.join(__dirname, '..');
const userHome = process.env.USERPROFILE || process.env.HOME;
const globalConfigRules = path.join(userHome, '.gemini', 'config', 'rules');
const globalConfigAgents = path.join(userHome, '.gemini', 'config', 'AGENTS.md');
const adminSunjayaRules = path.join('C:', 'Users', 'ASUS', 'Documents', 'Web Dev', 'sunjaya', 'Roleback', 'admin-sunjaya-dev', '.agents', 'rules');
const forceSkillsSync = process.argv.includes('--force-skills');
const targetArgIdx = process.argv.indexOf('--target');
const syncTarget = (targetArgIdx !== -1 && process.argv[targetArgIdx + 1] ? process.argv[targetArgIdx + 1] : 'antigravity').toLowerCase();
const validTargets = new Set(['antigravity', 'claude', 'codex', 'all']);
if (!validTargets.has(syncTarget)) {
  console.error(`❌ Invalid --target "${syncTarget}". Supported targets: antigravity | claude | codex | all`);
  process.exit(1);
}
const enableAntigravity = syncTarget === 'antigravity' || syncTarget === 'all';
const enableClaude = syncTarget === 'claude' || syncTarget === 'all';
const enableCodex = syncTarget === 'codex' || syncTarget === 'all';

// 0. Compute live dynamic counts from repository ground truth
const rootSkillsDir = path.join(repoRoot, 'skills');
const actualSkillDirs = fs.existsSync(rootSkillsDir)
  ? fs.readdirSync(rootSkillsDir, { withFileTypes: true }).filter(e => e.isDirectory()).map(e => e.name)
  : [];
const actualSkillCount = actualSkillDirs.length;

const rolesDir = path.join(repoRoot, '01-roles');
const roleTiers = ['orchestration', 'builders', 'reviewers', 'governance'];
const actualRoleCount = roleTiers.reduce((sum, tier) => {
  const dir = path.join(rolesDir, tier);
  if (!fs.existsSync(dir)) return sum;
  return sum + fs.readdirSync(dir).filter(f => f.endsWith('.md')).length;
}, 0);

const caseIndexPath = path.join(repoRoot, '04-case-bank', 'index.json');
const actualCaseCount = fs.existsSync(caseIndexPath)
  ? (JSON.parse(fs.readFileSync(caseIndexPath, 'utf8')).cases || []).length
  : 0;

console.log(`📊 Live Master Hub Inventory: ${actualSkillCount} skills | ${actualRoleCount} roles | ${actualCaseCount} verified cases`);

// 0b. Auto-sync live dynamic counts in governance docs to prevent drift
function syncCountsInFile(relPath, replacements) {
  const fullPath = path.join(repoRoot, relPath);
  if (!fs.existsSync(fullPath)) return;
  const original = fs.readFileSync(fullPath, 'utf8');
  let updated = original;
  for (const [pattern, replacement] of replacements) {
    updated = updated.replace(pattern, replacement);
  }
  if (updated !== original) {
    fs.writeFileSync(fullPath, updated, 'utf8');
    console.log(`✅ Auto-synced live counts in ${relPath}`);
  }
}

syncCountsInFile('AGENTS.md', [
  [/\b\d+ katalog skill\b/g, `${actualSkillCount} katalog skill`],
  [/## 4\. Katalog \d+ Skill Terdaftar/g, `## 4. Katalog ${actualSkillCount} Skill Terdaftar`],
  [/memanfaatkan \d+ skill terdaftar/g, `memanfaatkan ${actualSkillCount} skill terdaftar`],
  [/\*\*\d+ Kasus Produksi Terverifikasi\*\*/g, `**${actualCaseCount} Kasus Produksi Terverifikasi**`],
  [/4-Tier Hirarki Peran \(\d+ Spesialis\)/g, `4-Tier Hirarki Peran (${actualRoleCount} Spesialis)`]
]);

syncCountsInFile('README.md', [
  [/\*\*\d+ Skills\*\*/g, `**${actualSkillCount} Skills**`],
  [/\*\*\d+ Roles\*\*/g, `**${actualRoleCount} Roles**`],
  [/\*\*\d+ Verified Cases\*\*/g, `**${actualCaseCount} Verified Cases**`],
  [/## 5\. Ekosistem \d+ Skill Terdaftar/g, `## 5. Ekosistem ${actualSkillCount} Skill Terdaftar`],
  [/Seluruh \*\*\d+ skill\*\*/g, `Seluruh **${actualSkillCount} skill**`],
  [/\(Total \d+ Roles\)/g, `(Total ${actualRoleCount} Roles)`]
]);

syncCountsInFile(path.join('.agents', 'README.md'), [
  [/diperkuat oleh \d+ skill terdaftar/g, `diperkuat oleh ${actualSkillCount} skill terdaftar`],
  [/\(\d+ kasus produksi terverifikasi\)/g, `(${actualCaseCount} kasus produksi terverifikasi)`]
]);

syncCountsInFile(path.join('05-spoke-template', 'AGENTS.md'), [
  [/dan \d+ skill global\b/g, `dan ${actualSkillCount} skill global`],
  [/dari \*\*\d+ skill global\*\*/g, `dari **${actualSkillCount} skill global**`]
]);

syncCountsInFile(path.join('knowledge', 'spoke-adoption-guide.md'), [
  [/• \d+ Skills Global/g, `• ${actualSkillCount} Skills Global`],
  [/• \d+ Case Bank/g, `• ${actualCaseCount} Case Bank`],
  [/• \d+ Roles &/g, `• ${actualRoleCount} Roles &`],
  [/dari \*\*\d+ skill global\*\*/g, `dari **${actualSkillCount} skill global**`]
]);

syncCountsInFile(path.join('knowledge', 'hub-and-spoke-sync.md'), [
  [/• \d+ Roles &/g, `• ${actualRoleCount} Roles &`],
  [/• \d+ Skills &/g, `• ${actualSkillCount} Skills &`],
  [/• \d+ Verified Production Cases/g, `• ${actualCaseCount} Verified Production Cases`],
  [/katalog \d+ skill\b/g, `katalog ${actualSkillCount} skill`],
  [/Hirarki Peran \(\d+ Spesialis\)/g, `Hirarki Peran (${actualRoleCount} Spesialis)`]
]);

// 1. Ensure directories exist
if (!fs.existsSync(globalConfigRules)) {
  fs.mkdirSync(globalConfigRules, { recursive: true });
}

// 2. Updated content for agentic-ai-orchestration.md (dynamic counts)
const orchestrationContent = `# Multi-Agent Orchestration & Governance System (Agentic AI)

> **Universal Agentic Entry & Governance Rule**: Pedoman orkestrasi multi-agen, tata kelola arsitektur, 4-tier hirarki peran (${actualRoleCount} spesialis), 16 Expert Personas DNA, ${actualSkillCount} katalog skill, serta protokol proteksi basis data, sesi state, dan rekayasa antarmuka visual-first.

---

## 1. Arsitektur & Filosofi Sistem (OODA Loop)

Framework ini mengadopsi siklus **OODA (Observe -> Orient -> Decide -> Act)** dengan pemisahan peran secara tegas antara pelaksana (**Builder**) dan penguji (**Reviewer**) guna mengeliminasi *echo-chamber hallucination*.

### 4-Tier Hirarki Peran (${actualRoleCount} Spesialis) & 16 Expert Personas DNA:
1. **Generalist Tier (Koordinasi & Dekomposisi)**:
   - \`triage-router\`: Gerbang utama penerima instruksi (*Single Door Policy*), didukung persona **Jeff Bezos** (Working Backwards) & **Paul Graham** (Relentless Execution).
   - \`problem-decomposer\`: Memecah problem menjadi sub-task independen, acceptance criteria, dan dependensi terstruktur.
   - \`goal-tracker\`: Single Source of Truth, mengunci constraint yang sudah disepakati (\`established_constraints\`), melacak status sub-tugas agar agen tidak mengalami *context drift*.
   - \`domain-retriever\`: Menarik konteks arsitektur dari codebase menggunakan knowledge graph (\`graphify\`), didukung persona **Ben Thompson** (Aggregation Theory).
   - \`context-state-pruner\`: Memangkas noise konteks obrolan panjang tanpa menghilangkan esensi arsitektural.
   - \`synthesis-voice\`: Merangkum output multi-agen menjadi respon akhir yang kohesif, ramah, dan solutif.
2. **Specific Tier - Builders (Pelaksana Teknis)**:
   - \`backend-engineer\`: Desain API, skema DB, Redis atomic locking, auth, guard clauses, dan result pattern, didukung persona **Werner Vogels** (Design for Failure) & **DHH** (The Majestic Monolith).
   - \`frontend-engineer\`: Dual-ekosistem Next.js & Vue 3 / Nuxt 3 / Blade, UI/UX Pro Max, Tailwind, WebSockets, Creative Suite, dan WebGL 3D, didukung persona **Matias Duarte** (Material Metaphor) & **Alan Cooper** (Goal-Directed).
   - \`ui-ux-designer\`: Hierarki visual, micro-interactions, motion personality, dan design DNA, didukung persona **Don Norman** (Affordance & Mental Models).
   - \`ml-vision-engineer\`: Spesialis Machine Learning, Deep Learning, dan Computer Vision: clustering, classification, YOLOv8/v11, ONNX INT8 quantization, FastAPI backend, dan in-browser WebGPU.
   - \`web3-blockchain-architect\`: Pure Client-Side terminal, Solana Web3.js & Anchor, anti-hydration mismatch Next.js, zero-secret-leak, dan resilient RPC fallback, didukung persona **Anatoly Yakovenko** (High-Throughput Concurrency).
   - \`multimedia-video-engineer\`: Otomasi pemotongan video Shorts 9:16, timeline interaktif presisi milidetik, audio waveform snapping, dan The 3-Second Hook, didukung persona **MKBHD** & **Casey Neistat** (Retention Pacing).
   - \`copywriter\`: Copy deck, voice, mikrocopy humanis, dan penempatan nilai pasar, didukung persona **Seth Godin** (The Purple Cow).
   - \`ai-engineer\`: Arsitektur prompt terstruktur, alokasi token budget, skema JSON tool calling, dan isolasi prompt injection.
3. **Specific Tier - Reviewers (Penguji Kualitas & Ketahanan - No Self-Review)**:
   - \`qa-engineer\`: Boundary testing, concurrency/race condition test, automated E2E testing, didukung persona **James Bach** (Testing is not Checking).
   - \`security-engineer\`: Validasi OWASP Top 10, sanitasi input, rate limiting, auth token rotation, dan secret leaks.
   - \`product-manager\`: Keselarasan sasaran produk (PRD) dan pencegahan scope creep, didukung persona **Jeff Bezos** (PR/FAQ & Flywheel).
   - \`business-sales-manager\`: Viabilitas komersial, funnel penjualan, dan monetisasi, didukung persona **Aaron Ross** (Predictable Revenue) & **Patrick Campbell** (Value-Based Pricing).
   - \`user-test-professional\`: Evaluasi 10 Prinsip Heuristik Nielsen Norman, beban kognitif, dan friksi aksesibilitas WCAG AA.
   - \`data-cross-verifier\`: Verifikasi angka, klaim statistik, dan bebas data leakage.
   - \`code-reviewer\`: Kepatuhan clean code, modularitas, error handling, dan higienitas komentar.
4. **Governance & Metacognitive Tier**:
   - \`policy-schema-enforcer\`: Gerbang penegak aturan skema JSON/YAML, token audit, dan verifikasi Mandatory Delivery Gate, didukung persona **Kelsey Hightower** (Automation First, Zero-Magic).
   - \`tech-critic\`: Devil's advocate independen, menantang asumsi, mendeteksi fallacy, memeriksa halusinasi, dan mengawasi dual-approval Case-Bank, didukung persona **Charlie Munger** (Inversion & Pre-Mortem).
   - \`deadlock-fallback-resolver\`: Pemutus loop tanpa akhir (*circuit breaker*) dan strategi *graceful degradation*.
   - \`escalation-gate\`: Pencegat aksi destruktif untuk meminta klarifikasi pengguna (*Human-in-the-Loop*).

---

## 2. Aturan Operasional Utama & Guardrails

1. **Single Door Policy**: Pengguna cukup memberikan instruksi alami; \`triage-router\` yang mengorkestrasi agen-agen spesialis di latar belakang.
2. **Reviewer Independence (No Self-Review)**: Builder tidak boleh mereview kodenya sendiri. Setiap artefak builder wajib melalui verifikasi independen oleh Reviewer (\`qa-engineer\` atau \`tech-critic\`).
3. **Circuit Breaker Loop Pengerjaan Ulang**: Jika suatu task mengalami revisi >= 3 kali berturut-turut pada siklus QA-Builder, hentikan proses otomatis dan minta klarifikasi langsung kepada pengguna (*Human-in-the-Loop*).
4. **Session State Consistency**: Selalu periksa dan sinkronkan status \`active_goal\`, \`adopted_skills\`, dan sub-tugas pada \`session-state.json\` agar percakapan panjang tidak mengalami *context drift*.
5. **Katalog ${actualSkillCount} Skill Global**: Seluruh agen dapat memanfaatkan ${actualSkillCount} skill global yang terpasang di \`~/.gemini/config/skills/\` secara on-demand (*progressive disclosure*), termasuk \`commercial-value-strategist\` (lensa nilai jual, jalur uang *Money Path*, & strategi monetisasi lintas 5 arketipe proyek termasuk blueprint Clip Content Reward / CPM Campaign Payout, SaaS unit economics, E-Commerce/POS AOV, B2B Revenue Protection, & CLI kalkulator \`value_calc.py\`), \`cognitive-mentor\` (pendamping kognitif personal & pembelajaran lintas-bidang: penalaran 4-Pilar + analogi nyata + Inti Ingatan, paritas jujur Antigravity vs Claude untuk repo UI/animasi web, mental model DevOps VPS/Docker/Cloudflare/Microservice, literasi Sains, Crypto/Forex berbasis risiko, YouTube/X/IG/TikTok, & CLI Global Learning Vault \`~/.gemini/config/learning-vault.md\`), \`database-architect\` (arsitektur database modern, akurasi ACID & optimasi \`GET\` relasional multi-engine PostgreSQL 17/18 + Supabase, MySQL 8.4/MariaDB, SQLite WAL & ORM: anti-N+1/anti-Cartesian, \`LATERAL JOIN\`, Keyset pagination, Covering/Partial Indexes, UUIDv7, Views/MVs/SPs/Triggers, protokol Internet Research-First & \`sql_audit.py\`), \`supabase\` (ekosistem platform & Storage Buckets Supabase \`supabase/agent-skills\` MIT v0.1.2 + ekstensi hub: Private/Public Buckets dokumen & gambar, Signed URLs & Signed Upload URLs, \`storage.objects\` RLS + aturan upsert \`INSERT+SELECT+UPDATE\`, TUS resumable >6 MB, S3 protocol, Image Transformations, Auth/\`@supabase/ssr\` \`getClaims\`/\`getUser\`, Edge Functions, Realtime, \`pg_cron\`/\`pgmq\`, IPv4 pooler \`6543\`, CLI/MCP, live \`changelog.md\` & \`supabase_audit.py\`), \`lemo-opuscar\` (studio film pendek berbasis kode resmi Lemo-Opuscar v2.0 \`lemomo-ai/lemo-opuscar\`, kode MIT / docs CC BY-NC 4.0 + izin film komersial & klien: 99 gaya lintas 15 kategori, \`DIRECTOR.md\`/\`TECHNIQUE.md\`/\`MY-STYLES.md\`, sparse library di \`~/lemo-opuscar\`, \`setup.sh\` & \`lemo_helper.py\`), \`earshot\` (mesin SFX/foley/ambience & audio-listening CPU-only \`Leonxlnx/earshot\` v1.0, 100% MIT + CC0 aman SaaS: 922 desain suara, set \`ui\`/\`game\`/\`arcade\`/\`film\` + howler.js sprites, \`build\` + 99 resep, 252 film SFX bank, 20 MCP tools, \`modules/real-sound/\` & \`earshot_helper.py\`), \`voxcpm\` (TTS multibahasa bebas-tokenizer VoxCPM2 \`OpenBMB/VoxCPM\` 2B 48kHz, 30 bahasa incl. Indonesia/Melayu, Apache-2.0: Voice Design, Controllable/Ultimate Cloning, timestamps, LoRA, \`vLLM-Omni\`/\`llama.cpp-omni\` & \`voxcpm_helper.py\`), \`rea-video\` (forensik reverse-engineering video shot-per-shot \`JuneYaooo/rea-video\` Apache-2.0: deteksi live/AI/3D/code/mixed, stem vokal/musik/SFX, caption SRT/ASS, bedah momen/sulap, paket berlapis \`VIDEO.md\` + \`report.html\`/PDF & CLI \`videomd_helper.py\`), \`make-an-anime\` (studio produksi anime AI multi-shot hingga episode penuh \`makevoid/claude-make-an-anime\` MIT via Fal.ai GPT Image 2.6 + MiniMax H3 Max/Seedance 2.5 US + ElevenLabs + p5, wajib \`plan:approve\` & env \`FAL_AI_API_KEY\`, Ruby CLI \`mv.rb\` + MCP \`mcp.rb\` + \`preflight_check.py\`), \`remocn\` (katalog & workflow video Remotion 900+ komponen MIT \`Remocn/remocn\` via \`shadcn add @remocn/<name>\`: 4 workflow \`video\`/\`changelog\`/\`add\`/\`setup\`, agen \`video-director\` & \`scene-reviewer\`, 10 arketipe, MCP \`https://remocn.dev/mcp\` & CLI \`remocn_catalog.py\`), \`brief2mp4\` (pipeline text-to-video berbasis kode \`qualixar/brief2mp4\` v0.8.0 MIT: \`BRIEF.md\` -> \`SPEC.md\` -> \`final.mp4\` + \`REPORT.md\` berbukti, Film Mode dokumenter wajib sitasi sumber \`film.py\`, Character Kit 6 skin + lip-sync, 82 Art Forms \`art_route.py\`, self-check \`check_delivery.sh\`/\`check_clutter.py\` & 3D/Edit Pack opsional), \`instagram-agent\` (kit Instagram 13 modul write-only \`Jakeschincariol/instagram-agent-skill\` MIT, 0 API key & 6 skrip Python stdlib: \`hookscore.py\`, \`beats.py\`, \`caption.py\`, \`humanize.py\`, \`detect.py\`, \`swipe.py\`), \`motion-video-production\` (pipeline produksi video motion/promo/karakter 15-90d ber-gate 7 tahap \`harness/gate.py\`, Remotion \`carry\` probe & \`wordcut\`, HyperFrames, timeline browser \`edit.json\`, 29 gotchas & \`verify.sh\`), \`audio8-tts\` (TTS & zero-shot voice cloning ringkas \`Edge0-AI/Audio8_TTS\`: 0.6B Realistic Air 23 bahasa incl. Indonesia/Melayu Apache-2.0 via CUDA/SGLang Omni/llama.cpp GGUF & 0.1B CPU ONNX INT8 + \`audio8_helper.py\`), \`ffmpeg-skill\` (41 skrip Python stdlib editing video/audio lokal deterministik FFmpeg 6.1+: lossless cut, silence/filler removal, reframe 9:16, caption karaoke, HDR->SDR, loudness, multicam, 10 template delivery, verifikasi \`check.py\`/\`look.py\` & MCP server), \`clipy\` (perekam layar AI-native & pembaca video YouTube/Loom/lokal ke Markdown AREC v1.4 dengan transkrip, momen kunci & screenshot FFmpeg via \`@clipy/cli\` + \`arec_inspect.py\`), \`shot-director\` & \`still-to-film\` (bahasa kamera 22 gerakan + arahan ruang-waktu ala Nolan & pipeline gambar diam ke film WebGL2 depth-parallax \`depthshot.js\` + HyperFrames/Blender/finishing QA), \`video-shotcraft\` (video promo produk sinematik Remotion React/TSX dari screenshot nyata, 124 kartu resep / 150 shot, template Ink Press, Freesound SFX \`sfx-source.py\`, Motion Workbench \`:5198\` & runtime di \`~/video-shotcraft\`), \`comfyui\` (engine graf node modular AI media \`ComfyUI\` v0.46.0 core GPL-3.0 untuk gambar/video/audio/3D/vision, HTTP/WebSocket API \`:8188\`, \`extra_model_paths.yaml\` & helper CLI \`comfyui_helper.py\`), \`defensive-security-review\` (audit keamanan kode defensif berbasis *trust boundary*, 7-Point Defensive Triage Gate anti-false-positive, pola remediasi aman multi-stack & redaktor secret/PII \`redact_audit_log.py\`), \`edge0\` (framework inferensi streaming MoE lokal \`edge0-infer\` + \`edge0-strata\` untuk \`Edge0-145B\`/\`120B\`/\`35B\`, SSD expert offload, OpenAI/Anthropic local server & helper CLI \`edge0_client_check.py\`), \`pixelfx\` (244 efek VFX pixel-art prosedural zero-dependency, 3D acting hitstop/shake & ekspor sprite sheet Aseprite di \`~/pixelfx\`), \`logo-design\` (desain logo & identitas merek SVG profesional, 9 skrip Python \`svg_audit.py\`/\`concept_sheet.py\`/\`preview_sheet.py\`/\`export_variants.py\` & galeri 1.432 SVG di \`~/logo-design-skill\`), \`unslop\` (redline UI makeover 9-pass, snapshot URL live \`snapshot.mjs\`, aturan RTL & video morphing redline \`story.mjs\` oleh \`@heydamir\` CC BY 4.0), \`mocha\` (video character replacement end-to-end Wan2.1-T2V-14B cukup 1 mask frame-0 + 1-2 referensi via ComfyUI/Cloud GPU & helper \`prepare_mocha_job.py\`), \`posewear\` (12 galeri referensi visual pose/depth-pose/kostum/potret/ekspresi/pencahayaan & MCP \`posewear_*\` di \`~/posewear\`), \`code-animation-prompts\` (341 prompt gaya animasi kode 10 seri, pencarian \`styles.py\`, render \`window.renderAt(t)\` & arsip visual 196 stills di \`~/code-animation-prompts\`), \`habblaud\` (kantor virtual pixel-art lokal pemantau sesi Claude Code & Codex via SSE, subagen, kuota 5h/mingguan, timelapse & plugin lokal di \`~/habblaud\`), \`diorama\` (Three.js diorama miniatur interaktif pixel/stroked-toon/pixel-stroke, riset & lisensi aset komersial, animasi deterministik \`f(t)\` & 8 skrip QA Playwright), \`reelmimic\` (kloning gaya video referensi \`video-clone\` + Motion Score compiler, 6 engine animasi 2D cat air/anime/crayon/pixel/paper-cutout/whiteboard, \`music-to-video\` beatgrid & \`blender-product-film\`), \`webbrain\` (delegasi browser Chrome/Edge nyata yang sudah login via \`@webbrain/mcp-server\` & \`webbrain_extract\` JSON Schema), \`openmotion\` (Visual Timeline Studio + MCP \`openmotion_*\`, standar \`Motion.md\` brand-film remake & BYOK Multimodal Gateway), \`showtime\` (studio video 100% lokal tanpa cloud API: local TTS/music/SFX, PR/release/recap/repro dev videos, Manim/data explainers, audio-synced X-ray & \`showtime qa\`), \`hypit\` (SVML word-anchored viral video cloning & multi-variant UGC/ad factory via \`@hypit/hypit\`), \`ohmygame-studio\` (AI Game Studio MCP, Design & Asset Canvas, multiplayer, playable stories & automated playtest), \`herk-edit-kit\` & \`hyperframes\` (post-production rekaman kamera, Reels/Shorts 9:16, BPM showreel & engine HTML-native **HyperFrames v0.10.15+** Apache-2.0: 9 modul resmi + 19 SFX \`.mp3\` + ~450 blok + \`reverse-any-video\`/\`style-sampling\`/\`figma\`/\`slideshow\`/\`remotion-to-hyperframes\` + \`frame.md\` + \`video-beats\`), \`motlab\` & \`motlab-assets\` (studio produksi video canvas + viewer revisi visual + asset kit + render 4K WebCodecs), \`archify\` (interactive architecture diagrams & explainers), \`stack-diagram\` (architecture diagram with official logos), \`teardown\` (3D interactive machine simulator & exploded view) dan \`motionmaxxing\` (art direction motion graphics & viral video retention).
6. **Proteksi Basis Data Lokal & Tata Kelola SP/View (Zero-Direct-CRUD)**:
   - Pada proyek berbasis MySQL / PostgreSQL / phpMyAdmin (seperti \`adminShuttleV3\` dan \`admin-sunjaya\`), agen **DILARANG KERAS** mengeksekusi kueri mutasi (\`INSERT\`, \`UPDATE\`, \`DELETE\`, \`ALTER\`) langsung ke database lokal secara otonom.
   - Agen hanya bertugas menyusun query SQL terverifikasi agar pengguna sendiri yang mengeksekusinya di phpMyAdmin.
   - **Optimasi Stored Procedures & Database Views**: Pada modul laporan berat atau transaksi multi-tabel, agen proaktif menawarkan pembuatan Stored Procedure (\`sp_...\`) dan View (\`v_...\`) lengkap dengan error rollback handler, parameter binding, dan \`SQL SECURITY INVOKER\` (atau \`SET search_path = public, pg_temp\` pada Supabase/Postgres) agar logic reusable dan performa optimal.
7. **Protokol Onboarding 2 Pertanyaan**:
   - Pertanyaan 1 (Git Workflow): Apakah hasil development langsung di-push ke GitHub? Jika ya: \`git pull\` sebelum kerja, \`git pull\` sesudah kerja untuk validasi konflik, baru \`git push\`.
   - Pertanyaan 2 (Database & Storage): Apakah menggunakan Supabase (otomasi seed & bucket storage) atau MySQL/PostgreSQL/phpMyAdmin (Zero-Direct-CRUD SQL manual).
8. **Visual-First Engineering & Visual Anchor Protocol (Rule 32)**:
   - Dilarang keras melakukan *blind slicing* pada tugas antarmuka UI.
   - Di tahap Planning & Review, agen **WAJIB menyajikan ASCII Wireframe kasar** dan mengklarifikasi **Jangkar Referensi Visual (*Visual Anchor*)**:
     - *Metode A*: Minta/gunakan screenshot desain dari \`scratch/ui-references/\`.
     - *Metode B*: Kiblat desain acuan (Untitled UI / Stripe Dashboard / Vercel Dark Mode).
     - *Metode C*: Mockup visual AI via \`generate_image\` jika pengguna belum memiliki gambaran kasar.
   - Agen dilarang slicing menggunakan \`<div>\` mentah (eliminasi *Passive Skill Syndrome*), wajib aktifkan skill komponen terpasang (\`skills/untitled-ui\`, \`skills/shadcn-ui\`, \`skills/21st-dev\`).
   - Seluruh referensi visual wajib dipersistensikan di \`scratch/\` untuk memori session state yang tidak mengalami halusinasi.
9. **Core Flow vs. Edge-Case Audit, Simulasi Uji Dampak Data, Co-Developer Protection & Dynamic Timezone**:
   - **Audit Skenario Celah Lapangan & Pemisahan Core Flow**: Setiap tahap Planning, Review, Evaluasi & Fix-Bug wajib memeriksa sinkronisasi state-machine lintas menu/layar (*Single Source of Truth Guard*), batas waktu dinamis tanpa *premature lock*, validasi input ekstrem/duplikat, *race condition*, serta integritas tabel anak; lalu memisahkan temuan tegas ke **\`[CORE FLOW]\`** vs **\`[DI LUAR CORE FLOW / OPSIONAL PELENGKAP]\`** lengkap dengan **Tabel Simulasi Uji Dampak Berbasis Data Nyata (*read-only*)** dan **Matriks Target Perubahan** sebelum menyentuh kode.
   - **Co-Developer Non-Regression Guard**: Sebelum memodifikasi file proyek tim, periksa \`git blame\` / \`git diff\` agar tidak menimpa kode rekan tim secara sepihak.
   - **Zona Waktu Dinamis & Dual-Language**: Dilarang hardcode timezone statis; nilai DB (hari, status ENUM) wajib Bahasa Inggris baku sementara UI lokal Bahasa Indonesia.
   - **Data Engine Strategy & Anti-Jargon**: Deklarasikan \`Direct DB\` vs \`External API\` saat review; gunakan analogi bisnis nyata dan larang jargon kode di antarmuka pengguna.
10. **Inversion & Anti-Fallacy Veto**: Persona Charlie Munger pada \`tech-critic\` memiliki hak veto untuk menolak kode yang memuat *premature optimization*, asumsi rapuh, atau bias konfirmasi.
11. **Cognitive Mentor & Anti-Forgetfulness Protocol (Rule 02)**: Setiap penjelasan teknis, bugfix, keputusan arsitektur, atau sesi belajar lintas-bidang mengikuti penalaran 4-Pilar (Apa Masalahnya, Kenapa, Bagaimana + analogi nyata, Apa Solusinya) plus Inti Ingatan anti-lupa (terhubung ke vault global \`~/.gemini/config/learning-vault.md\`), verifikasi Internet-First, serta uji paritas jujur Antigravity vs Claude tanpa pernah menimpa aturan teknis lokal proyek (\`02-cognitive-mentor.md\`).
12. **Commercial Core-Value & Money-Path Protocol (Rule 03)**: Setiap tahap Planning, Review Fitur/Menu Baru, dan Evaluasi wajib menyertakan 1 blok ringkas nilai jual & jalur uang (Arketipe Mesin Uang, Money Path, KPI, & Celah Gagal Cair) yang adaptif untuk Clip Content Reward/CPM Payout, SaaS, E-Commerce/POS, Revenue Protection B2B, atau Agency ROI secara 100% additive tanpa paywall murahan di layar operasional dan tanpa angka fiktif (\`03-commercial-value-lens.md\`).
13. **Modular File Size Cap (<= 1.500 Baris), Rule of 2, Grandfather + Boy Scout & Zero Logic Drift**: Target ideal 200-800 baris, evaluasi pemecahan sejak > 1.000 baris, Hard Cap <= 1.500 baris untuk file kode sumber baru/refaktor lintas stack (cegah berkas raksasa >= 2.000 baris); file legacy > 1.500 baris tidak dibongkar mendadak tetapi fitur baru wajib diekstrak ke sub-modul terpisah tanpa mengubah hasil kalkulasi/API/UI (*Zero Logic Drift*). Audit via \`node .agents/scripts/check-file-size.mjs --changed\`.
14. **Post-Dev Visual Before-vs-After Recap, Scope/Parity Reality Check & Pre-Flight E2E Atlas**: Setiap selesai development/fix-bug wajib menyajikan Diagram Mermaid Before vs. After + Tabel Cakupan Data Nyata (tampil vs dikecualikan) + Cek Paritas Detail Sistem Referensi (bila ada acuan), serta menerapkan *Pre-Flight Atlas First*, *Zero-Bypass Hulu-ke-Hilir*, dan *Continuous Flow Enrichment* setiap sesi testing (SSOT: \`rules/01-workflow-discipline.md\` Bag. \`8\` & \`9\`).
15. **Production Hardening Suite (Zero Hardcoded Calc, Relative-Path HTTPS, Atomic Commit & Docs-First)**: Semua kalkulasi bisnis/finansial wajib 100% data real (tampil jujur + warning UI + blokir \`422\` bila master kosong, tanpa angka fallback tebakan); semua endpoint internal AJAX/fetch/JSON wajib relative path (anti Mixed-Content HTTPS); saran \`git commit\` dipisah atomic per fitur/menu bebas nama personal/sistem luar/meta-\`.agents\`; baca dok modul, modul saudara (*Sibling-Ref*), & *blast-radius* sebelum grep liar, jaga konsistensi token tema global, terapkan input sanitizer *opt-in*, & jalankan 5 cek Pre-Flight sebelum Playwright.
`;

const uiReasoningSrc = path.join(repoRoot, 'rules', '30-ui-component-reasoning.md');
const coreGuardrailsSrc = path.join(repoRoot, 'rules', '00-core-guardrails.md');
const workflowDisciplineSrc = path.join(repoRoot, 'rules', '01-workflow-discipline.md');
const cognitiveMentorSrc = path.join(repoRoot, 'rules', '02-cognitive-mentor.md');
const commercialValueSrc = path.join(repoRoot, 'rules', '03-commercial-value-lens.md');
const visualFirstSrc = path.join(repoRoot, 'rules', '32-visual-first-engineering.md');
const masterAgentsMd = path.join(repoRoot, 'AGENTS.md');

if (enableAntigravity) {
  fs.mkdirSync(globalConfigRules, { recursive: true });
  fs.writeFileSync(path.join(globalConfigRules, 'agentic-ai-orchestration.md'), orchestrationContent, 'utf8');
  console.log('✅ Updated ~/.gemini/config/rules/agentic-ai-orchestration.md');

  // 3. Copy universal rules to global config rules
  [
    { src: uiReasoningSrc, name: '30-ui-component-reasoning.md' },
    { src: coreGuardrailsSrc, name: '00-core-guardrails.md' },
    { src: workflowDisciplineSrc, name: '01-workflow-discipline.md' },
    { src: cognitiveMentorSrc, name: '02-cognitive-mentor.md' },
    { src: commercialValueSrc, name: '03-commercial-value-lens.md' },
    { src: visualFirstSrc, name: '32-visual-first-engineering.md' }
  ].forEach(item => {
    if (fs.existsSync(item.src)) {
      fs.copyFileSync(item.src, path.join(globalConfigRules, item.name));
      console.log('✅ Copied ' + item.name + ' to ~/.gemini/config/rules/');
    }
  });

  // 4. Sync AGENTS.md to global AGENTS.md
  if (fs.existsSync(masterAgentsMd)) {
    fs.copyFileSync(masterAgentsMd, globalConfigAgents);
    console.log('✅ Synced master AGENTS.md to ~/.gemini/config/AGENTS.md');
  }
}

// 5. Sync ALL rules, knowledge (including knowledge/catalog/), workflows from root to .agents/, 05-spoke-template/, & global catalog
function syncMarkdownTree(srcDir, dstDir) {
  if (!fs.existsSync(srcDir)) return;
  fs.mkdirSync(dstDir, { recursive: true });
  fs.readdirSync(srcDir, { withFileTypes: true }).forEach(entry => {
    const srcPath = path.join(srcDir, entry.name);
    const dstPath = path.join(dstDir, entry.name);
    if (entry.isDirectory()) {
      syncMarkdownTree(srcPath, dstPath);
    } else if (entry.name.endsWith('.md')) {
      fs.copyFileSync(srcPath, dstPath);
    }
  });
}

['rules', 'knowledge', 'workflows'].forEach(folder => {
  const rootDir = path.join(repoRoot, folder);
  const agentDir = path.join(repoRoot, '.agents', folder);
  const spokeDir = path.join(repoRoot, '05-spoke-template', folder);

  if (fs.existsSync(rootDir)) {
    if (fs.existsSync(agentDir)) syncMarkdownTree(rootDir, agentDir);
    if (fs.existsSync(spokeDir)) syncMarkdownTree(rootDir, spokeDir);
    console.log('✅ Synced all ' + folder + '/**/*.md to .agents/' + folder + '/ and 05-spoke-template/' + folder + '/');
  }
});

// 5a. Sync modular skill catalogs to ~/.gemini/config/knowledge/catalog/ so global AGENTS.md links resolve everywhere
const rootCatalogDir = path.join(repoRoot, 'knowledge', 'catalog');
const globalCatalogDir = path.join(userHome, '.gemini', 'config', 'knowledge', 'catalog');
if (enableAntigravity && fs.existsSync(rootCatalogDir)) {
  syncMarkdownTree(rootCatalogDir, globalCatalogDir);
  console.log('✅ Synced knowledge/catalog/*.md to ~/.gemini/config/knowledge/catalog/');
}

// 5b. Sync scripts from root scripts/ to internal .agents/scripts/, 05-spoke-template/scripts/, & global scripts
const rootScriptsDir = path.join(repoRoot, 'scripts');
const agentScriptsDir = path.join(repoRoot, '.agents', 'scripts');
const spokeScriptsDir = path.join(repoRoot, '05-spoke-template', 'scripts');
const globalScriptsDir = path.join(userHome, '.gemini', 'config', 'scripts');

if (!fs.existsSync(agentScriptsDir)) fs.mkdirSync(agentScriptsDir, { recursive: true });
if (!fs.existsSync(spokeScriptsDir)) fs.mkdirSync(spokeScriptsDir, { recursive: true });

['qa-kernel.php', 'check-file-size.mjs'].forEach(scriptFile => {
  const src = path.join(rootScriptsDir, scriptFile);
  if (fs.existsSync(src)) {
    fs.copyFileSync(src, path.join(agentScriptsDir, scriptFile));
    fs.copyFileSync(src, path.join(spokeScriptsDir, scriptFile));
    if (enableAntigravity && scriptFile === 'check-file-size.mjs') {
      fs.mkdirSync(globalScriptsDir, { recursive: true });
      fs.copyFileSync(src, path.join(globalScriptsDir, scriptFile));
    }
    console.log('✅ Synced script ' + scriptFile + ' to .agents/scripts/ and 05-spoke-template/scripts/');
  }
});

// 5c. Sync skills from root skills/ to .agents/skills/ and ~/.gemini/config/skills/
// Full copy when skill directory is missing (or --force-skills); incremental sync for SKILL.md, AGENTIC_ROUTING.md, and references/*.md
const agentSkillsDir = path.join(repoRoot, '.agents', 'skills');
const globalConfigSkills = path.join(userHome, '.gemini', 'config', 'skills');

function syncFileIfChanged(srcFile, dstFile) {
  if (!fs.existsSync(srcFile)) return false;
  if (fs.existsSync(dstFile)) {
    const srcBuf = fs.readFileSync(srcFile);
    const dstBuf = fs.readFileSync(dstFile);
    if (srcBuf.equals(dstBuf)) return false;
  }
  fs.mkdirSync(path.dirname(dstFile), { recursive: true });
  fs.copyFileSync(srcFile, dstFile);
  return true;
}

function syncSkillKeyDocs(srcSkill, targetSkill) {
  let updated = 0;
  for (const name of ['SKILL.md', 'AGENTIC_ROUTING.md']) {
    if (syncFileIfChanged(path.join(srcSkill, name), path.join(targetSkill, name))) {
      updated++;
    }
  }
  const srcRefs = path.join(srcSkill, 'references');
  if (fs.existsSync(srcRefs) && fs.statSync(srcRefs).isDirectory()) {
    for (const file of fs.readdirSync(srcRefs)) {
      if (file.endsWith('.md')) {
        if (syncFileIfChanged(path.join(srcRefs, file), path.join(targetSkill, 'references', file))) {
          updated++;
        }
      }
    }
  }
  return updated;
}

if (fs.existsSync(rootSkillsDir)) {
  let updatedAgentDocs = 0;
  let updatedGlobalDocs = 0;
  actualSkillDirs.forEach(skillName => {
    const srcSkill = path.join(rootSkillsDir, skillName);
    const targetAgentSkill = path.join(agentSkillsDir, skillName);
    const targetGlobalSkill = path.join(globalConfigSkills, skillName);

    if (forceSkillsSync || !fs.existsSync(targetAgentSkill)) {
      fs.cpSync(srcSkill, targetAgentSkill, { recursive: true, force: true });
      console.log('✅ Synced skill ' + skillName + ' to .agents/skills/');
    } else {
      updatedAgentDocs += syncSkillKeyDocs(srcSkill, targetAgentSkill);
    }

    if (enableAntigravity) {
      if (forceSkillsSync || !fs.existsSync(targetGlobalSkill)) {
        fs.cpSync(srcSkill, targetGlobalSkill, { recursive: true, force: true });
        console.log('✅ Synced skill ' + skillName + ' to ~/.gemini/config/skills/');
      } else {
        updatedGlobalDocs += syncSkillKeyDocs(srcSkill, targetGlobalSkill);
      }
    }
  });
  if (updatedAgentDocs > 0) console.log(`✅ Incrementally updated ${updatedAgentDocs} modified skill doc(s) in .agents/skills/`);
  if (enableAntigravity && updatedGlobalDocs > 0) console.log(`✅ Incrementally updated ${updatedGlobalDocs} modified skill doc(s) in ~/.gemini/config/skills/`);
}

// 5d. Optional multi-platform global sync (--target claude | codex | all)
function syncExternalAgentPlatform(label, baseDir, rootEntryName) {
  const rulesDir = path.join(baseDir, 'rules');
  const catalogDir = path.join(baseDir, 'knowledge', 'catalog');
  const skillsDir = path.join(baseDir, 'skills');
  fs.mkdirSync(rulesDir, { recursive: true });
  fs.mkdirSync(skillsDir, { recursive: true });

  if (fs.existsSync(masterAgentsMd)) {
    fs.copyFileSync(masterAgentsMd, path.join(rulesDir, 'agentic-ai-governance.md'));
    const entryPath = path.join(baseDir, rootEntryName);
    if (!fs.existsSync(entryPath)) {
      fs.copyFileSync(masterAgentsMd, entryPath);
      console.log(`✅ Created initial ~/${path.basename(baseDir)}/${rootEntryName} for ${label}`);
    }
  }
  if (fs.existsSync(rootCatalogDir)) {
    syncMarkdownTree(rootCatalogDir, catalogDir);
  }
  let updatedDocs = 0;
  let copiedCount = 0;
  actualSkillDirs.forEach(skillName => {
    const srcSkill = path.join(rootSkillsDir, skillName);
    const dstSkill = path.join(skillsDir, skillName);
    if (forceSkillsSync || !fs.existsSync(dstSkill)) {
      fs.cpSync(srcSkill, dstSkill, { recursive: true, force: true });
      copiedCount++;
    } else {
      updatedDocs += syncSkillKeyDocs(srcSkill, dstSkill);
    }
  });
  console.log(`✅ Synced ${label} (~/${path.basename(baseDir)}/): rules + catalog + ${copiedCount} copied / ${updatedDocs} updated skill doc(s)`);
}

if (enableClaude) {
  syncExternalAgentPlatform('Claude Code', path.join(userHome, '.claude'), 'CLAUDE.md');
}
if (enableCodex) {
  syncExternalAgentPlatform('OpenAI Codex CLI', path.join(userHome, '.codex'), 'AGENTS.md');
}

// 6. Sync compatible universal rules & blueprints to optional local companion project (skipped silently if absent)
if (enableAntigravity && fs.existsSync(adminSunjayaRules)) {
  if (fs.existsSync(uiReasoningSrc)) fs.copyFileSync(uiReasoningSrc, path.join(adminSunjayaRules, '30-ui-component-reasoning.md'));
  if (fs.existsSync(visualFirstSrc)) fs.copyFileSync(visualFirstSrc, path.join(adminSunjayaRules, '32-visual-first-engineering.md'));
  const adminSunjayaKnowledge = path.join('C:', 'Users', 'ASUS', 'Documents', 'Web Dev', 'sunjaya', 'Roleback', 'admin-sunjaya-dev', '.agents', 'knowledge');
  const spViewsKnowledgeSrc = path.join(repoRoot, 'knowledge', 'stored-procedures-and-views.md');
  const teamAlignKnowledgeSrc = path.join(repoRoot, 'knowledge', 'team-alignment-framework.md');
  if (fs.existsSync(adminSunjayaKnowledge)) {
    if (fs.existsSync(spViewsKnowledgeSrc)) fs.copyFileSync(spViewsKnowledgeSrc, path.join(adminSunjayaKnowledge, 'stored-procedures-and-views.md'));
    if (fs.existsSync(teamAlignKnowledgeSrc)) fs.copyFileSync(teamAlignKnowledgeSrc, path.join(adminSunjayaKnowledge, 'team-alignment-framework.md'));
  }
  console.log('✅ Synced compatible universal rules and blueprints to local companion project');
}

console.log(`🎉 Global & Spoke synchronization complete! (target: ${syncTarget})`);
