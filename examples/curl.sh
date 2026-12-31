#!/usr/bin/env bash
# Solve one Turnstile challenge, then check the key balance.
# Requires: curl. Usage: TURNSTILE_API_KEY=nxt_... ./curl.sh
set -euo pipefail

BASE_URL="${TURNSTILE_BASE_URL:-https://legacystore.store}"
: "${TURNSTILE_API_KEY:?Set TURNSTILE_API_KEY to your nxt_... API key}"
SITEKEY="${TURNSTILE_SITEKEY:-1x00000000000000000000AA}"
PAGE_URL="${TURNSTILE_PAGE_URL:-https://example.com/signup}"

echo "== POST /api/turnstile/v1/solve =="
curl --silent --show-error --fail-with-body \
  --max-time 140 \
  -X POST "$BASE_URL/api/turnstile/v1/solve" \
  -H "X-API-Key: $TURNSTILE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -d "{\"sitekey\":\"$SITEKEY\",\"url\":\"$PAGE_URL\",\"action\":\"register\",\"cdata\":\"session-12345\"}"
echo

echo "== GET /api/turnstile/v1/me =="
curl --silent --show-error --fail-with-body \
  --max-time 30 \
  "$BASE_URL/api/turnstile/v1/me" \
  -H "X-API-Key: $TURNSTILE_API_KEY" \
  -H "Accept: application/json"
echo
