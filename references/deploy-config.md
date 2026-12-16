# Deploy & Config

**What it is.** Deployment-time leaks and misconfig: `.env` committed, source maps in production, debug mode on, default/weak secrets, exposed framework internals, buckets/artifacts public, CI logs printing secrets.

**How to spot it.**
- `.env` / `.env.production` / `*.pem` tracked in git; `.gitignore` missing entries.
- `NEXT_PUBLIC_` misuse (non-public values exposed client-side); `NODE_ENV` not production; `DEBUG=true`.
- `productionBrowserSourceMaps: true` or `.map` files deployed publicly.
- Default credentials (`admin/admin`, `postgres`/`postgres`), `NEXTAUTH_SECRET`/JWT defaults like `"secret"`.
- Public storage buckets; CI echoing env vars.

**Evidence to demand.**
- `git ls-files` / `git log --diff-filter=A -- .env` output; the file:line of the bad config flag.
- Fetch of the exposed asset (e.g. `https://app/_next/static/...js.map`) proving reachability.

**Fix pattern.** Purge secrets from history and rotate; fix `.gitignore`; production env vars in the host's secret store; disable source maps or restrict them; enforce strong unique secrets at boot (fail fast); private buckets by default; mask secrets in CI logs.

**Default severity: High** (Critical when it exposes live credentials or PII at rest).
