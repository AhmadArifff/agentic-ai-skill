# VoxCPM2 CLI, Python API & Serving Reference

Verified against `OpenBMB/VoxCPM` (`src/voxcpm/cli.py` and `README.md`).

---

## 1. Python API (Official `voxcpm` Package)

### A. Basic TTS & Voice Design (48kHz output, no reference audio)
```python
from voxcpm import VoxCPM
import soundfile as sf

model = VoxCPM.from_pretrained("openbmb/VoxCPM2", load_denoiser=False)

# Standard synthesis (auto-detects any of 30 languages)
wav = model.generate(
    text="VoxCPM2 menghasilkan narasi 48kHz yang natural tanpa tag bahasa.",
    cfg_value=2.0,
    inference_timesteps=10,
    seed=42,
)
sf.write("demo.wav", wav, model.tts_model.sample_rate)

# Voice Design: prepend "(natural language voice description)" to text
wav_design = model.generate(
    text="(A young woman, warm and gentle narrator voice, calm pace)Hello, welcome to our briefing.",
    cfg_value=2.0,
    inference_timesteps=10,
    seed=42,
)
sf.write("voice_design.wav", wav_design, model.tts_model.sample_rate)
```

### B. Controllable Voice Cloning (VoxCPM2 only)
```python
# Clone timbre from reference clip + steer style via "(...)"
wav = model.generate(
    text="(slightly faster, cheerful tone)This keeps the speaker timbre while changing delivery.",
    reference_wav_path="speaker.wav",
    cfg_value=2.0,
    inference_timesteps=10,
    seed=42,
)
sf.write("controllable_clone.wav", wav, model.tts_model.sample_rate)
```

### C. Ultimate Cloning (Audio Continuation + Maximum Similarity)
```python
# Pass BOTH prompt_wav_path + exact prompt_text (and optionally reference_wav_path for extra similarity)
# Do NOT prepend "(control)" instructions in Ultimate Cloning mode
wav = model.generate(
    text="This continues directly from the reference recording's exact rhythm and nuance.",
    prompt_wav_path="speaker.wav",
    prompt_text="Exact verbatim transcript of speaker.wav.",
    reference_wav_path="speaker.wav",
    cfg_value=2.0,
    inference_timesteps=10,
    seed=42,
)
sf.write("ultimate_clone.wav", wav, model.tts_model.sample_rate)
```

### D. Streaming Synthesis
```python
import numpy as np
import soundfile as sf

chunks = list(model.generate_streaming(text="Streaming synthesis yields chunks incrementally."))
wav = np.concatenate(chunks)
sf.write("streaming.wav", wav, model.tts_model.sample_rate)
```

### E. ModelScope Mirror Download (Offline / China Mirror)
```python
from modelscope import snapshot_download
from voxcpm import VoxCPM

snapshot_download("OpenBMB/VoxCPM2", local_dir="./pretrained_models/VoxCPM2")
model = VoxCPM.from_pretrained("./pretrained_models/VoxCPM2", load_denoiser=False)
```

---

## 2. Official CLI (`voxcpm design | clone | batch`)

Verified flags from `src/voxcpm/cli.py`:
- Common model/inference flags:
  - `--hf-model-id openbmb/VoxCPM2` or `--model-path ./local_dir`
  - `--device auto|cpu|mps|cuda|cuda:0`
  - `--cfg-value 2.0` (range `0.1 - 10.0`, recommended `1.0 - 3.0`)
  - `--inference-timesteps 10` (range `1 - 100`, recommended `4 - 30`)
  - `--seed 42`, `--no-denoiser`, `--no-optimize`, `--cache-dir`, `--local-files-only`
- LoRA inference flags:
  - `--lora-path ./checkpoints/finetune_lora`
  - `--lora-r 32 --lora-alpha 32 --lora-dropout 0.0`
  - `--lora-disable-lm`, `--lora-disable-dit`, `--lora-enable-proj`
- Optional timestamps (requires `pip install "voxcpm[timestamps]"`):
  - `--timestamps --timestamp-level word|char --timestamp-language en|id|zh`

```bash
# Voice design
voxcpm design --text "Welcome to our launch." --control "Warm male narrator, steady pace" --seed 42 --output out.wav

# Controllable clone
voxcpm clone --text "Welcome to our launch." --reference-audio speaker.wav --control "calm, confident" --output out.wav

# Ultimate clone (NO --control allowed)
voxcpm clone --text "Welcome to our launch." --prompt-audio speaker.wav --prompt-text "Exact ref transcript." --reference-audio speaker.wav --output out.wav

# Batch file (one line per utterance)
voxcpm batch --input batch_input.txt --output-dir outs --seed 42

# Gradio Web Demo
python app.py --port 8808 --device auto
```

---

## 3. High-Throughput Serving & On-Device C++ GGUF

### A. vLLM-Omni (OpenAI-Compatible `/v1/audio/speech`)
```bash
# Server (GPU host, requires vllm==0.19.0 + vllm-omni)
vllm serve openbmb/VoxCPM2 --omni --port 8000

# Client request
curl http://localhost:8000/v1/audio/speech \
  -H "Content-Type: application/json" \
  -d '{"model":"openbmb/VoxCPM2","input":"Hello from VoxCPM2 on vLLM-Omni!","voice":"default"}' \
  --output out.wav
```

### B. Nano-vLLM-VoxCPM (~0.13 RTF on RTX 4090)
```python
from nanovllm_voxcpm import VoxCPM
import numpy as np, soundfile as sf

server = VoxCPM.from_pretrained(model="/path/to/VoxCPM2", devices=[0])
chunks = list(server.generate(target_text="Fast batched serving with Nano-vLLM."))
sf.write("out.wav", np.concatenate(chunks), 48000)
server.stop()
```

### C. On-Device C++ GGUF (`llama.cpp-omni`, No Python Runtime)
Weights: `DennisHuang648/VoxCPM2-GGUF` (HuggingFace) -> 1 BaseLM (`VoxCPM2-BaseLM-Q8_0.gguf` or `F16`) + `VoxCPM2-Acoustic-F16.gguf`.
```bash
# Basic / Voice Design
./build/bin/voxcpm2-cli -t "(Warm narrator)Hello from GGUF." -o out.wav VoxCPM2-BaseLM-Q8_0.gguf VoxCPM2-Acoustic-F16.gguf

# Controllable clone
./build/bin/voxcpm2-cli -t "Cloned voice." -r speaker.wav -o clone.wav VoxCPM2-BaseLM-Q8_0.gguf VoxCPM2-Acoustic-F16.gguf

# Ultimate clone
./build/bin/voxcpm2-cli -t "Target text." --prompt-wav speaker.wav --prompt-text "transcript of speaker.wav" -o clone.wav VoxCPM2-BaseLM-Q8_0.gguf VoxCPM2-Acoustic-F16.gguf
```
Key flags: `--cfg`, `--timesteps`, `--seed`, `--temperature`, `--stream`.
