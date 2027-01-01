# LegacyStore Turnstile Solver API — OpenAPI specification

OpenAPI 3.0.3 specification and integration examples for the **LegacyStore
Turnstile Solver API**: solve Cloudflare Turnstile in a real browser and get a
ready-to-use token. Supports synchronous `POST /solve` and CapSolver-compatible
asynchronous `createTask` / `getTaskResult`.

- API page, docs and playground: https://legacystore.store/turnstile
- Base URL: `https://legacystore.store`
- Authentication: `X-API-Key: nxt_...` header (or `clientKey` in body/query for async endpoints)
- CORS: `Access-Control-Allow-Origin: *` on all four public routes; `OPTIONS` preflight supported
- Support: support@legacystore.store

## Files

| File | Description |
| --- | --- |
| [`openapi.yaml`](openapi.yaml) | Canonical OpenAPI 3.0.3 spec (direct API, `X-API-Key` security) |
| [`openapi.json`](openapi.json) | Same spec as JSON |
| [`openapi.gateway.yaml`](openapi.gateway.yaml) | Gateway variant for RapidAPI / API.market (no consumer-facing `X-API-Key`; the marketplace injects the backend key) |
| [`openapi.gateway.json`](openapi.gateway.json) | Same gateway variant as JSON |
| [`examples/`](examples/) | curl, Python and Node.js examples |
| [`assets/`](assets/) | Logo (SVG, PNG 512, PNG 500) |

Public URLs:

- https://gladiolt.github.io/legacystore-turnstile-api/openapi.yaml
- https://gladiolt.github.io/legacystore-turnstile-api/openapi.json
- https://gladiolt.github.io/legacystore-turnstile-api/openapi.gateway.yaml
- https://gladiolt.github.io/legacystore-turnstile-api/assets/logo.svg
- https://gladiolt.github.io/legacystore-turnstile-api/assets/logo-512.png

## Endpoints

| Method | Path | Description |
| --- | --- | --- |
| `POST` | `/api/turnstile/v1/solve` | Solve a Turnstile challenge and return the token (synchronous). |
| `GET` | `/api/turnstile/v1/me` | API key status, token balance and last usage time. |
| `POST` | `/api/turnstile/v1/createTask` | Create an async task (flat body or CapSolver-style `task`); returns `{errorId: 0, taskId}` immediately. |
| `POST` / `GET` | `/api/turnstile/v1/getTaskResult` | Poll a task: `processing`, `ready` with `solution.token`, or a logical error. |

### Request body (`POST /api/turnstile/v1/solve`)

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `sitekey` | string | yes | 8–64 chars, `^[A-Za-z0-9_-]{8,64}$`. Test key: `1x00000000000000000000AA`. |
| `url` | string | yes | Public http(s) page URL, ≤2048 chars. No localhost/private IPs/credentials. |
| `action` | string | no | Optional Turnstile `action`, ≤64 chars. |
| `cdata` | string | no | Optional Turnstile `cdata`, ≤255 chars. |

`timeout_ms` is not a request field in the current API (server-controlled; allow
up to 130 s for a sync response). Unknown fields are ignored.

### Async API (CapSolver-compatible)

`POST /api/turnstile/v1/createTask` accepts either a flat body
(`sitekey`, `url`, optional `action`/`cdata`) or a CapSolver-style body:

```json
{
  "clientKey": "nxt_...",
  "task": {
    "type": "TurnstileTaskProxyless",
    "websiteURL": "https://example.com/signup",
    "websiteKey": "1x00000000000000000000AA",
    "action": "login"
  }
}
```

Response: `{"errorId":0,"taskId":"<uuid>"}`. Poll `getTaskResult` with the
`taskId` in the JSON body or query string, and the key in `X-API-Key` or
`clientKey`:

- while solving: `{"errorId":0,"status":"processing"}`
- ready: `{"errorId":0,"status":"ready","solution":{"token":"0.e2F4...c91a"}}`
- logical errors: `{"errorId":1,"errorCode":"...","errorDescription":"..."}`

One token is reserved on `createTask` and charged only when the solve succeeds
(refunded on solver error or task expiry). Repeated polling returns the same token
without charging again. Result TTL is 10 minutes; queue limits are 10 pending
tasks per key (HTTP 429 `ERROR_QUEUE_LIMIT`) and 50 total (HTTP 503
`ERROR_QUEUE_FULL`); the 30/min rate limit is shared with sync `/solve`, polling
is limited to 600/min.

## Quick start

```bash
curl -X POST https://legacystore.store/api/turnstile/v1/solve \
  -H "X-API-Key: nxt_..." \
  -H "Content-Type: application/json" \
  -d '{"sitekey":"1x00000000000000000000AA","url":"https://example.com/signup","action":"register"}'
```

```json
{
  "ok": true,
  "token": "0.e2F4...c91a",
  "sitekey": "1x00000000000000000000AA",
  "elapsed_ms": 21400,
  "remaining_tokens": 247
}
```

Submit `token` immediately as the `cf-turnstile-response` value on the target page.

## Billing and limits

- Price: **$0.0004 per token = $0.40 per 1,000 successful solves**, sold per token
  (integer 1…1,000,000), no packages and no volume discounts. Amounts are rounded
  up to the nearest cent (1 token → $0.01, 100 → $0.04, 257 → $0.11, 1,000 → $0.40).
- Free trial: 100 tokens once per account.
- One token per successful solve (HTTP 200, `ok: true`); errors and timeouts are free.
- Rate limit: 30 requests per minute per API key and caller IP (shared by `/solve` and `createTask`).
- Typical solve time: 15–27 seconds. Sync `/solve` blocks for the result (allow up to 130 s); async `createTask` + `getTaskResult` avoids long-held connections.
- CORS: all four public API routes send `Access-Control-Allow-Origin: *` and answer `OPTIONS` preflight.

## Errors

| HTTP | Body fields | Meaning |
| --- | --- | --- |
| `400` | `error` | Invalid `sitekey`, `url`, `action` or `cdata`. |
| `401` | `error` | Missing or invalid `X-API-Key`. |
| `402` | `error`, `remaining_tokens` | No tokens left. |
| `403` | `error` | API key disabled. |
| `429` | `error`, `retry_after` + `Retry-After` header | Rate limit exceeded. |
| `502` | `error`, `remaining_tokens` | Solver failure/timeout; reserved token refunded. |

Async endpoints return logical errors as HTTP 200 with `errorId: 1`, `errorCode`
and `errorDescription` (`ERROR_KEY_DOES_NOT_EXIST`, `ERROR_KEY_DISABLED`,
`ERROR_BAD_PARAMS`, `ERROR_TASK_TYPE`, `ERROR_ZERO_BALANCE`,
`ERROR_TASK_NOT_FOUND`, `ERROR_TASK_EXPIRED`, `ERROR_CAPTCHA_UNSOLVABLE`),
and queue/rate limits as HTTP 429 (`ERROR_RATE_LIMIT`, `ERROR_QUEUE_LIMIT`) or
HTTP 503 (`ERROR_QUEUE_FULL`).

## Examples

- [`examples/curl.sh`](examples/curl.sh)
- [`examples/python.py`](examples/python.py)
- [`examples/node.mjs`](examples/node.mjs)

Spec and examples are provided for API integration; the API and documentation
are proprietary to LegacyStore. Terms: https://legacystore.store/terms
