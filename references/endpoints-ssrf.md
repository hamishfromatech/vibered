# Endpoints & SSRF

**What it is.** Server-side request forgery and dangerously open endpoints: fetching a user-supplied URL server-side (webhooks, link previews, image proxies, importers), unauthenticated admin/debug routes, verbose error endpoints, open redirects.

**How to spot it.**
- `fetch(userUrl)`, `axios.get(req.body.url)`, `got(url)` where `url` comes from the request, with no host allow-list.
- No block on internal ranges (`169.254.169.254` metadata, `127.0.0.0/8`, `10/8`, `192.168/16`, `::1`).
- Debug/status endpoints (`/api/debug`, `/api/admin`, `/_next/data` leaks, stack traces in responses).
- Open redirects: `res.redirect(req.query.next)` with no validation.

**Evidence to demand.**
- File:line of the fetch and the absence of allow-listing.
- Reproducible request demonstrating the fetch (e.g. pointing at a collaborator/canary URL you control, or an internal address returning distinguishable content). Do not hit real internal infrastructure you do not own.

**Fix pattern.** Allow-list schemes and hosts; resolve and pin DNS, reject private/reserved ranges post-resolution; block redirects or re-validate after each hop; strip/disable debug endpoints in production; generic error responses.

**Default severity: High** (Critical if it reaches cloud metadata/credentials).
