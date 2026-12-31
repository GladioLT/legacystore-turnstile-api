#!/usr/bin/env python3
"""Solve one Cloudflare Turnstile challenge and check the key balance.

Requires Python 3.8+ (standard library only).
Usage: TURNSTILE_API_KEY=nxt_... python python.py
"""
import json
import os
import sys
import urllib.error
import urllib.request

BASE_URL = os.environ.get("TURNSTILE_BASE_URL", "https://legacystore.store").rstrip("/")
API_KEY = os.environ.get("TURNSTILE_API_KEY")
if not API_KEY:
    sys.exit("Set TURNSTILE_API_KEY to your nxt_... API key")


def call(method: str, path: str, payload=None):
    """Return (http_status, parsed_json). Allows up to 140 s for a solve."""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(
        BASE_URL + path,
        data=data,
        method=method,
        headers={
            "X-API-Key": API_KEY,
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=140) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")
        try:
            return exc.code, json.loads(body)
        except json.JSONDecodeError:
            return exc.code, {"ok": False, "error": body or f"HTTP {exc.code}"}


status, solved = call(
    "POST",
    "/api/turnstile/v1/solve",
    {
        "sitekey": os.environ.get("TURNSTILE_SITEKEY", "1x00000000000000000000AA"),
        "url": os.environ.get("TURNSTILE_PAGE_URL", "https://example.com/signup"),
        "action": "register",
        "cdata": "session-12345",
    },
)
print("solve:", status, json.dumps(solved, indent=2))

if status != 200 or not solved.get("ok"):
    sys.exit(1)

# Submit solved["token"] to the target site as cf-turnstile-response.
print("token:", solved["token"])
print("remaining tokens:", solved["remaining_tokens"])

status, me = call("GET", "/api/turnstile/v1/me")
print("me:", status, json.dumps(me, indent=2))
