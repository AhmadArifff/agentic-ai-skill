# Katalog Klaster 05: AI Media/LLM, Vision, Diagram & Dev Observability (9 Skill)

Katalog lengkap 9 skill rekayasa Machine Learning/Computer Vision, runtime AI lokal (ComfyUI, Edge0 MoE, Unlimited SVG), visualisasi arsitektur sistem, knowledge graph kode, perekam konteks video, dan monitor kantor agen lokal.

---

## Matriks Keputusan Cepat (AI, Diagram & Observability Routing)

| Tujuan Proyek | Pilih Skill Ini |
| :--- | :--- |
| **Diagram arsitektur cloud/tech stack dengan logo vendor resmi (HTML/PNG/TSX)** | `stack-diagram` |
| **Diagram interaktif 10 tipe (workflow/sequence/ERD/state) & One-Page Explainer** | `archify` |
| **Peta knowledge graph codebase/dokumen, god nodes & community detection** | `graphify` |
| **Training/deploy ML & Computer Vision (PyTorch, YOLO, XGBoost, ONNX WebGPU)** | `ml-vision` |
| **Konversi gambar raster (PNG/JPG/CAD/diagram/foto) menjadi `<svg>` editable via model neural** | `unlimited-svg` |
| **Workflow graf node AI media lokal/API (Flux, Wan, Hunyuan3D, SAM 3)** | `comfyui` |
| **Inferensi lokal LLM MoE besar via SSD offload (`localhost:8000/v1`)** | `edge0` |
| **Tonton YouTube/Loom/rekam layar jadi konteks Markdown AREC v1.4 untuk agen** | `clipy` |
| **Pantau sesi lokal Claude Code & Codex di kantor virtual pixel-art (`:4747`)** | `habblaud` |

---

## Daftar Lengkap 9 Skill

- `archify`: Diagram interaktif mandiri (*standalone HTML*) dan One-Page Explainer (10 tipe: architecture, workflow, sequence, dataflow, lifecycle/state, ERD, class, tree, timeline, waterfall), penelusuran path tracing, visual inspection, dark/light theme, ekspor image/SVG/WebM, dan verifikasi automated gate CLI (`node bin/archify.mjs finalize`).
- `clipy`: Perekam layar AI-native & pembaca konteks video ke Markdown **AREC v1.4** (`clipy-recorder/clipy`, Apache-2.0, `@clipy/cli`): menonton YouTube/Loom/video lokal (`clipy context import`), merekam layar/mikrofon atau halaman headless (`clipy record --local`, `clipy session start/stop`) lengkap dengan transkrip on-device, momen kunci & screenshot FFmpeg, plus helper CLI `scripts/arec_inspect.py`.
- `comfyui`: Engine graf node modular AI media (`Comfy-Org/ComfyUI` v0.46.0, lisensi core GPL-3.0 terpisah) untuk generasi & edit gambar/video/audio/3D/vision (Flux, Qwen Image, Wan 2.1/2.2, LTX-Video, HunyuanVideo, ACE-Step, Hunyuan3D, SAM 3), otomasi HTTP/WebSocket API (`:8188`), `extra_model_paths.yaml`, mode `--offline`/`--disable-partner-nodes`, serta helper CLI zero-dependency `scripts/comfyui_helper.py` (probe server, validasi API vs UI JSON, ekstraksi workflow PNG).
- `edge0`: Framework inferensi streaming MoE lokal open-source (`Edge0-AI/Edge0` v0.3.2, kode Apache-2.0 + `edge0-strata` MIT, lisensi model Edge0/Qwen Community terpisah) untuk `Edge0-145B`/`120B`/`35B` via `edge0-infer`, SSD expert offload (`--mmap-experts`, `--resident-budget-gib`), dual-GPU `--peer-device`, OpenAI/Anthropic local server (`localhost:8000/v1`), serta helper CLI zero-dependency `scripts/edge0_client_check.py`.
- `graphify`: Pembentuk knowledge graph persisten dari kode, dokumen, paper, gambar, dan video (`graphify-out/`): mendeteksi god nodes, community clustering, dan penelusuran relasi/path arsitektur sebelum pencarian liar.
- `habblaud`: Kantor virtual pixel-art lokal (`http://localhost:4747`, Node 22.12+ zero runtime deps / Docker) untuk memantau sesi Claude Code & Codex secara real-time via SSE (ruangan per proyek, subagen, timer shell latar belakang, kuota 5 jam/mingguan, event PR/CI GitHub, Day Timelapse, My Day analytics, live terminal & plugin izin/pesan lokal; aplikasi standalone di `~/habblaud`).
- `ml-vision`: Rekayasa Machine Learning, Deep Learning, & Computer Vision: clustering (K-Means, DBSCAN), classification (XGBoost, LightGBM, Random Forest), PyTorch/CNN/ViT/YOLO, optimasi ONNX INT8/FP16, FastAPI async microservice, ONNX Runtime WebGPU di browser, serta TFLite/CoreML mobile.
- `stack-diagram`: Diagram arsitektur cloud, monorepo, dan service topology bergaya engineering-drawing dengan logo resmi (AWS, GCP, Azure, K8s, svgl, devicon), orthogonal routing bebas tabrakan label, serta output multi-format (self-contained HTML offline, PNG light/dark, dan TSX React).
- `unlimited-svg`: Model multimodal neural **Image-to-SVG** (`baidu/Unlimited-SVG`, kode MIT, `arXiv:2612.24780`, DeepSeek-OCR DeepEncoder `2048x2048 -> 1024` vision tokens + ~0.5B parameter aktif MoE) untuk mengubah gambar raster (CAD, diagram, chart, UI, ilustrasi, foto) menjadi `<svg>` terstruktur & editable hingga 30.000 token via Transformers (`infer_hf.py`), vLLM (`:10000/v1`), Hugging Face ZeroGPU Space, plus CLI CPU-safe `scripts/svg_helper.py` (`recommend-temp`, `prep`, `extract`, `validate`, `probe`). (Berbeda dari `logo-design` yang membuat logo baru dari brief & `motlab-assets` yang menggambar aset prosedural lewat kode.)
