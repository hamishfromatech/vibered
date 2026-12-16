# Headers & CORS

**What it is.** Missing or dangerous HTTP security headers and permissive CORS: `Access-Control-Allow-Origin: *` with credentials, reflected Origin, missing CSP/HSTS/X-Frame-Options/nosniff, `X-Powered-By` disclosure.

**How to spot it.**
- `Access-Control-Allow-Origin` echoing the request `Origin` **and** `Access-Control-Allow-Credentials: true`.
- `cors({ origin: true })` / `origin: '*'` on authenticated APIs.
- No `Content-Security-Policy`, `Strict-Transport-Security`, `X-Content-Type-Options: nosniff`, `X-Frame-Options`/`frame-ancestors`.
- Framework defaults leaking versions (`X-Powered-By: Next.js`).

**Evidence to demand.**
- Response headers from the deployed/local app (`curl -i`) with the missing/dangerous lines.
- A cross-origin fetch proof: credentialed request from a foreign origin succeeding (browser or curl with Origin header + cookies).

**Fix pattern.** Strict allow-list of origins (exact match, no reflection), never `*` with credentials; set CSP (start with report-only), HSTS, `nosniff`, `frame-ancestors 'none'` or explicit parent list; remove `X-Powered-By`; `helmet` (Express) or Next.js `headers()` config.

**Default severity: Medium** (High when credentialed CORS reflection enables cross-origin data theft).
