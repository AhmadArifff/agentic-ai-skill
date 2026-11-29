# Edge0 Local Server API & Security Reference

Reference distilled from `Edge0-AI/Edge0` (`edge0-infer/docs/local-server.md` and `edge0-infer/docs/edge0-145b.md`, v0.3.2).

## 1. Endpoints

Default bind address: `http://127.0.0.1:8000`.

| Method & Path | Purpose | Notes |
| :--- | :--- | :--- |
| `GET /health` | Readiness probe | Answered by `edge0-infer serve`; for delegated models also carries `edge0-strata` fields. |
| `GET /status` | Live telemetry, totals, `current`, `last`, `recent_requests` (last 100) | Does **not** take the generation lock; safe to poll during inference. |
| `GET /v1/models` | List loaded model alias | Includes Edge0 extensions `context_length` and `capabilities` (`thinking`, `thinking_default`). |
| `GET /v1/models/{id}` | Inspect single model alias | Same extensions as above; wrong alias returns `404 model_not_found`. |
| `POST /v1/chat/completions` | OpenAI Chat Completions (sync & SSE stream) | Extensions: `reasoning_content`, `rejected_tool_calls`, top-level `metrics`. |
| `POST /v1/responses` | OpenAI Responses API (sync & SSE stream) | Ordered `reasoning`, `message`, `function_call` items with monotonic `sequence_number`. |
| `POST /v1/messages` | Anthropic Messages API (sync & SSE stream) | IDs prefixed `msg_`, content blocks `thinking` / `text` / `tool_use`, no ping events. |
| `POST /v1/messages/count_tokens` | Anthropic input token counting | Excluded from `recent_requests` when successful. |
| `GET /v1/status`, `/metrics`, `/props` | Delegated `edge0-strata` pass-through | Available when running delegated models (`145B`/`120B`) so Strata tools work unchanged. |

## 2. Authentication & Network Exposure Rules

1. **Loopback clients** (`127.0.0.0/8`, `::1`, IPv4-mapped loopback) are exempt from token checks and may pass any nonempty placeholder API key (required by official SDK constructors).
2. **Non-loopback listeners** (e.g., `--host 0.0.0.0` or LAN IP):
   - **MUST** specify `--api-key-file <path>`. Startup fails before model load if the file is missing, unreadable, or empty (whitespace trimmed).
   - **Every** non-loopback request, including `/health`, `/status`, and `/v1/models`, must send either:
     - `Authorization: Bearer <token>`, or
     - `x-api-key: <token>`
   - Auth headers are verified by `edge0-infer serve` and are **never forwarded** to the child `edge0-strata` loopback process.
   - Tokens and conversation text are never written into `/status` or default stderr request logs.

## 3. Strict Validation, Concurrency & Error Codes

- **Strict JSON schema**: Unknown fields return HTTP `400` with `error.param` and `error.message` ending in `: <field path>` (example: `Unknown field: messages.name`). Do not pass vendor-specific extra parameters that Edge0 does not declare.
- **Concurrency difference**:
  - **Native engine (`edge0-35b`)**: Single active inference at a time; overlapping requests immediately receive `429` (`code: "busy"`).
  - **Delegated `edge0-strata` (`edge0-145b`, `edge0-120b`)**: Concurrent requests wait in `edge0-strata`'s internal queue instead of immediately returning `429`.
- **Nondeterminism note on `edge0-strata`**: Even at `temperature=0`, `edge0-strata` decoding is not bit-for-bit identical across runs because adaptive suffix-draft verify windows resize dynamically based on round timings.

### Error Status Mapping

| Condition | HTTP Status | OpenAI `error.code` | Anthropic `error.type` |
| :--- | :---: | :--- | :--- |
| Unknown/invalid field or mismatched tool result | `400` | `invalid_parameter` / `invalid_argument` / `unsupported_parameter` | `invalid_request_error` |
| Unsupported capability or input exceeds context | `400` | `unsupported_value` / `context_length_exceeded` | `invalid_request_error` |
| Missing/invalid LAN token | `401` | `authentication_error` | `authentication_error` |
| Wrong model alias | `404` | `model_not_found` | `not_found_error` |
| Request payload too large | `413` | `request_too_large` | `request_too_large` |
| Native engine busy | `429` | `busy` | `rate_limit_error` |
| Server shutting down | `503` | `shutting_down` | `overloaded_error` |
| Other native error | `500` | Native category | `api_error` |

Note on streaming failures: once HTTP 200 SSE headers are sent, Chat sends an error object and closes without `[DONE]`; Responses emits `response.failed`; Messages emits an `error` event and closes without `message_delta`/`message_stop`.

## 4. Engine `metrics` Extension

Completed generations include a top-level `metrics` object alongside `usage` (in streaming Chat, requires `stream_options={"include_usage": True}`):
- `first_token_seconds`: engine time to first token (TTFT) in seconds.
- `decode_tokens_per_second`: request decode throughput.
- `memory_peak_bytes`: process lifetime peak memory (`physical` or `resident` per `memory_peak_metric`).

Derived prefill speed formulas:
- Chat: `(prompt_tokens - prompt_tokens_details.cached_tokens) / first_token_seconds`
- Messages: `usage.input_tokens / first_token_seconds` (already excludes `cache_read_input_tokens`)

## 5. Client Integration Examples

### OpenAI Streaming with Usage + Metrics (`openai==3.26.1`)

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="local")
stream = client.chat.completions.create(
    model="edge0_145b",
    messages=[{"role": "user", "content": "Write a 3-line haiku about MoE."}],
    stream=True,
    stream_options={"include_usage": True},
)
for chunk in stream:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="", flush=True)
```

### Vision Request (`image_url`, requires `strata-vision` enabled)

```python
from openai import OpenAI

client = OpenAI(base_url="http://127.0.0.1:8000/v1", api_key="local")
resp = client.chat.completions.create(
    model="edge0_145b",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": "Describe the diagram."},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64,<BASE64>"}},
        ],
    }],
)
```

### Delegated `/status` Field Caveat

When `edge0-infer serve` proxies `edge0-strata`:
- Memory breakdown and expert load counters in `/status` are `null` (`n/a`).
- In-flight `current.generated_tokens` counts streamed text fragments forwarded by the proxy; completed records (`last`, `recent_requests`, `totals`) always record the engine's exact reported token counts.
