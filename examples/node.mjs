// Solve one Cloudflare Turnstile challenge and check the key balance.
// Requires Node.js 18+ (built-in fetch). Usage:
//   TURNSTILE_API_KEY=nxt_... node node.mjs

const BASE_URL = (process.env.TURNSTILE_BASE_URL || 'https://legacystore.store').replace(/\/$/, '');
const API_KEY = process.env.TURNSTILE_API_KEY;
if (!API_KEY) {
  console.error('Set TURNSTILE_API_KEY to your nxt_... API key');
  process.exit(1);
}

async function call(method, path, body) {
  const res = await fetch(BASE_URL + path, {
    method,
    headers: {
      'X-API-Key': API_KEY,
      'Content-Type': 'application/json',
      Accept: 'application/json',
    },
    body: body === undefined ? undefined : JSON.stringify(body),
    signal: AbortSignal.timeout(140_000), // a solve can take up to ~130 s
  });
  let data;
  try {
    data = await res.json();
  } catch {
    data = { ok: false, error: `non-JSON response (HTTP ${res.status})` };
  }
  return { status: res.status, data };
}

const solved = await call('POST', '/api/turnstile/v1/solve', {
  sitekey: process.env.TURNSTILE_SITEKEY || '1x00000000000000000000AA',
  url: process.env.TURNSTILE_PAGE_URL || 'https://example.com/signup',
  action: 'register',
  cdata: 'session-12345',
});
console.log('solve:', solved.status, JSON.stringify(solved.data, null, 2));

if (solved.status !== 200 || !solved.data.ok) {
  process.exit(1);
}

// Submit solved.data.token to the target site as cf-turnstile-response.
console.log('token:', solved.data.token);
console.log('remaining tokens:', solved.data.remaining_tokens);

const me = await call('GET', '/api/turnstile/v1/me');
console.log('me:', me.status, JSON.stringify(me.data, null, 2));
