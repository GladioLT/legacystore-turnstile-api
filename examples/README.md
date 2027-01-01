# Examples

All examples call the same endpoints:

- `POST /api/turnstile/v1/solve` — returns a Turnstile token for a sitekey and page URL (sync).
- `GET /api/turnstile/v1/me` — returns the key status, balance and last usage time.
- `POST /api/turnstile/v1/createTask` + `POST/GET /api/turnstile/v1/getTaskResult` — CapSolver-compatible async flow.

Pricing: $0.0004/token ($0.40 per 1,000 successful solves), sold per token; 100 free trial tokens once per account.

Set `TURNSTILE_API_KEY` to your key (`nxt_...`). Optionally override
`TURNSTILE_BASE_URL` (default `https://legacystore.store`), `TURNSTILE_SITEKEY`
(default Cloudflare test sitekey `1x00000000000000000000AA`) and
`TURNSTILE_PAGE_URL` (default `https://example.com/signup`).

```bash
# curl
TURNSTILE_API_KEY=nxt_... bash curl.sh

# Python 3.8+, standard library only
TURNSTILE_API_KEY=nxt_... python python.py

# Node.js 18+
TURNSTILE_API_KEY=nxt_... node node.mjs
```

Notes:

- A solve is synchronous and can take up to ~130 seconds (typical 15–27 s). All
  examples set a 140 s HTTP timeout.
- `action` and `cdata` are optional. `timeout_ms` is not a request parameter in
  the current API; unknown fields are ignored.
- A successful solve costs one token. Any error response (400/401/402/403/429/502)
  costs nothing; 429 includes `retry_after` and a `Retry-After` header.
- Submit the returned `token` to the target page immediately as the
  `cf-turnstile-response` value; Turnstile tokens are single-use and short-lived.

Example success response:

```json
{
  "ok": true,
  "token": "0.e2F4...c91a",
  "sitekey": "1x00000000000000000000AA",
  "elapsed_ms": 21400,
  "remaining_tokens": 247
}
```

Example `/me` response:

```json
{
  "ok": true,
  "id": "tsk_0123456789abcdef",
  "name": "Starter",
  "tokens": 1000,
  "used": 253,
  "remaining": 747,
  "status": "active",
  "lastUsedAt": "2026-12-31T19:00:00.000Z"
}
```
