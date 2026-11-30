# VoxCPM2 Fine-Tuning, Hardware Sizing & Deployment Guide

Verified against `OpenBMB/VoxCPM` (`conf/voxcpm_v2/voxcpm_finetune_lora.yaml`, `conf/voxcpm_v2/voxcpm_finetune_all.yaml`, and `README.md`).

---

## 1. Model Comparison Matrix

| Metric | VoxCPM2 (Recommended) | VoxCPM1.5 | VoxCPM-0.5B |
| :--- | :--- | :--- | :--- |
| **Parameters** | 2B | 0.6B / 0.8B | 0.5B / 0.6B |
| **Output Sample Rate** | **48kHz** (from 16kHz input) | 44.1kHz | 16kHz |
| **LM Token Rate** | 6.25Hz | 6.25Hz | 12.5Hz |
| **Languages** | **30** + 9 Chinese dialects | 2 (zh, en) | 2 (zh, en) |
| **Voice Design** | Yes | No | No |
| **Controllable Cloning** | Yes (`--reference-audio`) | No | No |
| **Ultimate Cloning** | Yes (`--prompt-audio` + text) | Yes | Yes |
| **SFT & LoRA** | Yes | Yes | Yes |
| **VRAM (Inference)** | ~8 GB | ~6 GB | ~5 GB |
| **RTF (RTX 4090 PyTorch / Nano-vLLM)** | ~0.30 / ~0.13 | ~0.15 / ~0.08 | ~0.17 / ~0.10 |
| **License** | Apache-2.0 | Apache-2.0 | Apache-2.0 |

---

## 2. Runtime Decision Tree

| Hardware Environment | Recommended Backend | Notes |
| :--- | :--- | :--- |
| **Single NVIDIA GPU (>=8 GB VRAM, CUDA 12+)** | `voxcpm` Python/CLI (Python `3.10-3.12`) | Simplest setup; supports Voice Design, Cloning, LoRA hot-swap, & `voxcpm[timestamps]` |
| **Production Multi-User / OpenAI API** | `vLLM-Omni` (`vllm serve openbmb/VoxCPM2 --omni --port 8000`) | PagedAttention, continuous batching, standard `/v1/audio/speech` endpoint |
| **Max Single-Server GPU Throughput** | `Nano-vLLM-VoxCPM` | RTF ~0.13 on RTX 4090, FastAPI server & async batching |
| **Apple Silicon (M1-M4 Metal) / Edge C++** | `llama.cpp-omni` (`VoxCPM2-BaseLM-Q8_0.gguf` + `Acoustic-F16.gguf`) | Zero Python runtime; ~1.76 RTF on M4 Pro Metal; also `VoxCPMANE` (ANE) |
| **Windows / Linux CPU-Only Laptop** | Remote `vLLM-Omni` server OR `llama.cpp-omni` (CPU/Vulkan) OR `VoxCPM-ONNX` | Avoid running PyTorch 2B on CPU for long scripts; for fast local CPU cloning consider `audio8-tts` 0.1B ONNX INT8 |

---

## 3. SFT & LoRA Fine-Tuning (`VoxCPM2`)

With **5-10 minutes of clean labeled audio**, LoRA adapts VoxCPM2 to a specific speaker, accent, language, or domain.

### Training Commands (from cloned `OpenBMB/VoxCPM` repo)
```bash
# Parameter-efficient LoRA (recommended)
python scripts/train_voxcpm_finetune.py --config_path conf/voxcpm_v2/voxcpm_finetune_lora.yaml

# Full SFT fine-tuning
python scripts/train_voxcpm_finetune.py --config_path conf/voxcpm_v2/voxcpm_finetune_all.yaml

# Interactive WebUI for training & inference
python lora_ft_webui.py   # http://localhost:7860
```

### Upstream VoxCPM2 LoRA Config Defaults (`conf/voxcpm_v2/voxcpm_finetune_lora.yaml`)
```yaml
pretrained_path: /path/to/VoxCPM2/
train_manifest: /path/to/train.jsonl
val_manifest: null
sample_rate: 16000        # AudioVAE encoder input rate
out_sample_rate: 48000    # AudioVAE decoder output rate
batch_size: 2
grad_accum_steps: 8       # effective batch size = 16
num_workers: 8
preprocessing_num_workers: 8
num_iters: 1000
log_interval: 10
valid_interval: 500
save_interval: 500
learning_rate: 0.0001     # Full SFT uses 0.00001
weight_decay: 0.01
warmup_steps: 100
max_steps: 1000
max_batch_tokens: 8192
max_grad_norm: 1.0
save_path: /path/to/checkpoints/finetune_lora
tensorboard: /path/to/logs/finetune_lora
lambdas:
  loss/diff: 1.0
  loss/stop: 1.0
lora:
  enable_lm: true
  enable_dit: true
  enable_proj: false
  r: 32
  alpha: 32
  dropout: 0.0
```
Set `distribute: true` and `hf_model_id: "openbmb/VoxCPM2"` when sharing LoRA checkpoints without exposing local machine paths.
