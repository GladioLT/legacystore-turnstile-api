# LegacyStore Turnstile Solver API — OpenAPI specification

OpenAPI 3.0.3 specification and integration examples for the **LegacyStore
Turnstile Solver API**: solve Cloudflare Turnstile in a real browser and get a
ready-to-use token from one HTTPS POST.

- API page, docs and playground: https://legacystore.store/turnstile
- Base URL: `https://legacystore.store`
- Authentication: `X-API-Key: nxt_...` header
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

### Request body (`POST /api/turnstile/v1/solve`)

| Field | Type | Required | Notes |
| --- | --- | --- | --- |
| `sitekey` | string | yes | 8–64 chars, `^[A-Za-z0-9_-]{8,64}$`. Test key: `1x00000000000000000000AA`. |
| `url` | string | yes | Public http(s) page URL, ≤2048 chars. No localhost/private IPs/credentials. |
| `action` | string | no | Optional Turnstile `action`, ≤64 chars. |
| `cdata` | string | no | Optional Turnstile `cdata`, ≤255 chars. |

`timeout_ms` is not a request field in the current API (server-controlled; allow
up to 130 s for a response). Unknown fields are ignored.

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

- One token per successful solve (HTTP 200, `ok: true`); errors and timeouts are free.
- 30 requests per minute per API key and caller IP.
- Typical solve time 15–27 seconds; synchronous response, wait up to 130 seconds.
- Plans: 100 free trial tokens; Starter $1.40 / 1,000; Volume 10k $13.00
  ($1.30 / 1,000); Volume 50k $60.00 ($1.20 / 1,000); Volume 100k $110.00
  ($1.10 / 1,000). Prices in USD; one token = one successful solve.

## Errors

| HTTP | Body fields | Meaning |
| --- | --- | --- |
| `400` | `error` | Invalid `sitekey`, `url`, `action` or `cdata`. |
| `401` | `error` | Missing or invalid `X-API-Key`. |
| `402` | `error`, `remaining_tokens` | No tokens left. |
| `403` | `error` | API key disabled. |
| `429` | `error`, `retry_after` + `Retry-After` header | Rate limit exceeded. |
| `502` | `error`, `remaining_tokens` | Solver failure/timeout; reserved token refunded. |

## Examples

- [`examples/curl.sh`](examples/curl.sh)
- [`examples/python.py`](examples/python.py)
- [`examples/node.mjs`](examples/node.mjs)

Spec and examples are provided for API integration; the API and documentation
are proprietary to LegacyStore. Terms: https://legacystore.store/terms
