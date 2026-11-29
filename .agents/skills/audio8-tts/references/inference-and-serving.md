# Audio8 TTS Inference, SGLang Omni, llama.cpp GGUF & ONNX Reference

Reference distilled from `Edge0-AI/Audio8_TTS` (`guides/inference.md`, `guides/deployment.md`, `guides/llama-cpp.md`, and `onnx_runtime_0_1b_int8/README.md`).

## 1. PyTorch / Transformers CLI (`audio8_tts_infer.py`)

Requires Python 3.10+ (3.11+ recommended for 0.1B), CUDA GPU recommended for
0.6B, and `transformers >=4.57.0,<5`.

### Single Utterance (Zero-Shot Voice Cloning)
```bash
python audio8_tts_infer.py \
  --model Edge0/Audio8-TTS-Realistic-Air \
  --text "Selamat datang di Audio8 TTS. Suara ini dihasilkan secara lokal." \
  --reference-audio reference.wav \
  --reference-text "Transkrip tepat dari rekaman referensi." \
  --output outputs/clone.wav
```

### Batch JSONL Synthesis (Best for Scripts Split <= 150 Chars)
Each line of `data/prompts.jsonl` is an independent JSON object (relative
`reference_audio` paths resolve from the manifest directory):
```json
{"id":"seg_001","text":"Kalimat pertama yang ringkas.","reference_audio":"audio/ref.wav","reference_text":"Transkrip tepat."}
{"id":"seg_002","text":"Kalimat kedua tanpa suara referensi."}
```
```bash
python audio8_tts_infer.py \
  --model Edge0/Audio8-TTS-Realistic-Air \
  --input-jsonl data/prompts.jsonl \
  --output-dir outputs/batch \
  --batch-size 2
```
Outputs `manifest.jsonl` and `failures.jsonl`; skips existing WAVs unless `--overwrite` is passed.

## 2. SGLang Omni OpenAI-Compatible Serving (`:8010`)

High-throughput GPU service with paged attention, dynamic batching (up to 32
concurrent requests), and CUDA Graph support (measured 0.691 s warm p50 /
0.116 RTF on NVIDIA H20 BF16).

### Pinned Tested Compatibility
- `sglang-omni`: commit `68a572348837f7b004857b4b07993c20ade4c017` (`0.1.0`)
- `sglang`: `0.5.8`, `PyTorch`: `2.9.1+cu128`, `transformers`: `4.57.1` (`<5`)
- Attention backend: defaults to `fa3` on Hopper (H20/H100) and auto-switches to `flashinfer` on consumer Blackwell GPUs (e.g., RTX 5090, CC 12.0). Override via `AUDIO8_TTS_ATTENTION_BACKEND=flashinfer`.

### Launch (`0.6B Realistic Air`)
```bash
CUDA_VISIBLE_DEVICES=0 \
SGLANG_OMNI_ROOT=/opt/sglang-omni \
MODEL=./model/Audio8-TTS-Realistic-Air \
AUDIO8_TTS_ENABLE_TORCH_COMPILE=1 \
AUDIO8_TTS_STREAM_ENABLED=1 \
HOST=127.0.0.1 PORT=8010 \
./sglang_omni/scripts/run_server.sh
```
For `0.1B` Falcon-H1 hybrid, pass `CONFIG=./sglang_omni/configs/audio8_tts_0_1b.yaml` and `MODEL_NAME=audio8/tts-0.1b`.

### OpenAI-Compatible Speech Request (Cloning + Optional SSE Streaming)
```bash
curl -sS --fail-with-body \
  -H "Content-Type: application/json" \
  -d '{
    "model": "audio8/tts-0.6b",
    "input": "This sentence uses the reference voice.",
    "response_format": "wav",
    "temperature": 0.8,
    "top_p": 0.95,
    "top_k": 50,
    "references": [{
      "audio_path": "/data/reference.wav",
      "text": "The exact transcript of the reference recording."
    }]
  }' \
  http://127.0.0.1:8010/v1/audio/speech \
  -o audio8_clone.wav
```
- `audio_path` must be readable inside the server environment; max 1 reference per request, TP=1.
- For SSE streaming, set server env `AUDIO8_TTS_STREAM_ENABLED=1` and request `"stream": true, "response_format": "pcm"` (Base64 PCM chunks in `audio.data`).

## 3. Native C++ `llama.cpp` / GGUF Runtime (`Realistic Air`, `:8080`)

Zero Python, zero PyTorch, zero ONNX Runtime at inference time. Uses one shared
**3.76 GB** F32 bundle (`llama-cpp/` inside `Edge0/Audio8-TTS-Realistic-Air`):
- `audio8-runtime.json`, `conversion-manifest.json`, `SHA256SUMS`
- `models/slow-f32.gguf`, `models/fast-f32.gguf`, `models/codebook_embeddings.f32`, `models/audio8-realistic-codec-f32.gguf`

### Build & Integrity Verification
- Pinned upstream `llama.cpp` commit: `d854d98bae598388ecea1ed84396587e5edc326d` (apply `python llama_cpp/prepare.py --source vendor/llama.cpp`).
- Verify downloaded bundle with stdlib Python:
  `python -S llama_cpp/converter/convert_audio8_realistic.py --verify-only --output-dir model/Audio8-TTS-Realistic-Air/llama-cpp`
- Always pass `--audio8-model-dir <path>/llama-cpp` (NOT its `models/` child).
- Platform caveats: Linux CPU & Linux CUDA (`-DGGML_CUDA=ON -DAUDIO8_CODEC_CUDA=ON -DGGML_CUDA_FORCE_CUBLAS=ON`) are tested; macOS recommends CPU (`--gpu-layers 0`, Metal experimental); Windows MSVC build instructions are untested upstream.

### CLI & HTTP Server (`:8080`)
```bash
# CLI mono 44.1 kHz float32 WAV
llama-tts \
  --audio8-model-dir model/Audio8-TTS-Realistic-Air/llama-cpp \
  --text "Hello from native Audio8." \
  --reference-audio reference.wav \
  --reference-text "Exact transcript." \
  --output hello.wav --gpu-layers 0 --threads 4 --seed 0 --max-frames 512 --report hello.json

# HTTP server (single-flight; concurrent requests receive 429)
llama-server \
  --audio8-model-dir model/Audio8-TTS-Realistic-Air/llama-cpp \
  --reference-dir /path/to/references \
  --host 127.0.0.1 --port 8080 --threads 4 --gpu-layers 0
```
Endpoints:
- `GET /health`
- `POST /v1/audio/speech` (`model: "audio8"`, `input`, `response_format: "wav"`, optional `reference_audio` relative to `--reference-dir` + `reference_text`)
- `POST /audio8/stream` (SSE events `start`, `audio` with `pcm_base64`, `done`/`error`)
- `POST /audio8/cancel/<request_id>`

## 4. `0.1B` CPU ONNX INT8 Runtime (`:8024`, Windows & Linux)

Dedicated Falcon-H1 hybrid CPU runtime (`onnx_runtime_0_1b_int8/`, always uses
`CPUExecutionProvider`, primarily Chinese & English; subject to **Audio8
Community License v1.0**):

```powershell
# Windows PowerShell setup inside onnx_runtime_0_1b_int8/
py -3 -m pip install -U huggingface_hub
hf download Edge0/audio8-TTS-0.1B-ONNX-INT8 --local-dir model
.\setup.ps1
.\.venv\Scripts\python.exe scripts\register_default_voice.py

# Single CLI inference
.\run_infer.ps1 --text "Hello from Audio8 0.1B CPU." --voice default --max-new-tokens 128 --output outputs\test.wav

# Local Web UI + HTTP API at http://127.0.0.1:8024 (Swagger at /docs)
.\start_server.ps1
Invoke-WebRequest http://127.0.0.1:8024/api/health
.\stop_server.ps1
```
Endpoints: `/api/health`, `/api/tts`, `/api/tts/stream`, `/api/tts/cancel`,
`/api/voices`, `/api/voices/register`, `/api/registration/status`, and
OpenAI-compatible `/v1/audio/speech`.
