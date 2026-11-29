# ComfyUI Local HTTP/WebSocket API & Workflow Automation Reference

Reference distilled from `Comfy-Org/ComfyUI` v0.46.0 (`script_examples/basic_api_example.py`, `script_examples/websockets_api_example.py`, and `comfy/cli_args.py`).

## 1. Core HTTP & WebSocket Endpoints

Default bind address: `http://127.0.0.1:8188` (configure with `--listen` and `--port`).

| Method & Path | Purpose | Key Details |
| :--- | :--- | :--- |
| `GET /system_stats` | Server version, Python/PyTorch/VRAM telemetry | Ideal health & GPU readiness probe. |
| `GET /queue` | Pending and currently running jobs | Returns `queue_running` and `queue_pending`. |
| `GET /object_info` | Full registry of installed node classes & input schemas | Use `GET /object_info/{class_type}` to inspect one node cheaply without pulling megabytes of JSON. |
| `POST /prompt` | Enqueue an API Prompt Graph | JSON body: `{"prompt": {...}, "client_id": "<uuid>", "prompt_id": "<optional-uuid>"}`. |
| `GET /history` / `GET /history/{prompt_id}` | Completed execution outputs & filenames | Output assets live under `history[prompt_id]["outputs"][node_id]["images"|"videos"|"audio"]`. |
| `GET /view?filename=...&subfolder=...&type=output` | Download generated image/video/audio bytes | `type` is usually `output`, `temp`, or `input`. |
| `POST /upload/image` | Upload input/mask image into `input/` | Multipart form upload (`image`, optional `subfolder`, `overwrite`). |
| `POST /interrupt` | Abort the currently executing graph | Useful for cancellation hooks in app backends. |
| `WS /ws?clientId=<uuid>` | Live node progress, previews & completion events | Completion signal: JSON message `type == "executing"` with `data.node is None` and matching `data.prompt_id`. Binary frames carry latent previews (`out[8:]`). |

## 2. API Prompt JSON vs Canvas UI JSON

### Valid API Prompt Graph (Accepted by `POST /prompt`)
Exported via **File -> Export (API)** in ComfyUI:
```json
{
  "3": {
    "class_type": "KSampler",
    "inputs": {
      "seed": 42,
      "steps": 20,
      "cfg": 8,
      "sampler_name": "euler",
      "scheduler": "normal",
      "denoise": 1,
      "model": ["4", 0],
      "positive": ["6", 0],
      "negative": ["7", 0],
      "latent_image": ["5", 0]
    }
  },
  "4": {
    "class_type": "CheckpointLoaderSimple",
    "inputs": {
      "ckpt_name": "model.safetensors"
    }
  }
}
```
Every wired connection is a 2-element array: `["<source_node_id>", <output_slot_index>]`.

### Canvas UI Workflow JSON (NOT Accepted by `POST /prompt`)
Saved via regular **Save**; has top-level `"nodes": [...]` and `"links": [...]` with canvas coordinates (`pos`, `size`, `widgets_values`). Always re-export via **File -> Export (API)** before calling `/prompt`.

## 3. Minimal Python Queue + Poll Client Pattern (Zero External Deps)

When you do not want to install `websocket-client`, you can enqueue via `POST /prompt` and poll `GET /history/{prompt_id}` (for real-time progress bars or latent previews, use `websocket-client` against `ws://127.0.0.1:8188/ws?clientId=<uuid>` and always call `ws.close()` after each job to prevent connection leaks):

```python
import json
import os
import time
import urllib.parse
import urllib.request
import uuid

BASE = os.environ.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")

def run_api_workflow(prompt_graph: dict, timeout_s: int = 300) -> dict:
    prompt_id = str(uuid.uuid4())
    payload = {"prompt": prompt_graph, "client_id": str(uuid.uuid4()), "prompt_id": prompt_id}

    # Optional: inject Comfy Partner API key strictly from environment variable
    api_key = os.environ.get("COMFY_ORG_API_KEY")
    if api_key:
        payload["extra_data"] = {"api_key_comfy_org": api_key}

    req = urllib.request.Request(
        f"{BASE}/prompt",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        resp.read()

    deadline = time.monotonic() + timeout_s
    while time.monotonic() < deadline:
        with urllib.request.urlopen(f"{BASE}/history/{prompt_id}", timeout=15) as resp:
            history = json.loads(resp.read().decode("utf-8"))
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(1.0)
    raise TimeoutError(f"ComfyUI job {prompt_id} did not finish within {timeout_s}s")
```

## 4. Production Backend Integration Guardrails

- **Multi-tenant output cleanup**: Start ComfyUI with `--force-output-rerun` if your worker deletes output files after uploading them to object storage; this forces `OUTPUT_NODE=True` nodes to rewrite files while keeping upstream graph nodes cached (partner API nodes remain excluded so paid calls do not re-bill).
- **Disable embedded workflow metadata if outputs are public**: By default ComfyUI embeds the full `prompt` and `workflow` JSON inside generated PNG/media metadata (recoverable by dragging the file onto the canvas or running `comfyui_helper.py extract-png-workflow`). Start with `--disable-metadata` if public user downloads should not expose internal prompt templates.
- **Prompt syntax tips**:
  - Weighting: `(keyword:1.2)` or `(keyword:0.8)`
  - Wildcards: `{red|blue|green}`
  - Textual inversion embeddings: `embedding:name`
  - Comments inside prompt boxes: `// inline comment`
