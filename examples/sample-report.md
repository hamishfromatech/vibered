# VibeRed Audit — vibered-demo-victim @ 2b16a6c (main) — 2026-12-17

> VibeRed reports likely issues, not a guarantee of security.

**Scope & authorisation:** `examples/vulnerable-app/` inside `hamishfromatech/vibered` — deliberately vulnerable training app owned by the auditor's org. Local static + git-history analysis and local exploit replay only; no external systems touched.
**Stack:** Next.js 14.2.5 · Supabase (Postgres, RLS) · Stripe · TypeScript
**Harness:** A-Coder CLI agent (Neo), model `inkling-2-small` (ollama-cloud), driving `vibered-mcp` v0.1.0 tools + manual review. Wall-clock for the audit→fix→re-scan loop: ~2 minutes of tool-measured work (marker file `date +%s` bracket); whole session incl. setup longer, not precisely tracked.
**Verdict:** 5 Critical · 3 High · 0 Medium/Low — **do not deploy.**

## How this was produced (commands)

```bash
cd mcp && uv sync
# audit
scan_secrets(path="examples/vulnerable-app", include_history=True)
scan_repo(path="examples/vulnerable-app")
scan_deps(path="examples/vulnerable-app", online=True)   # OSV + npm registry
# fix applied on branch fix/vibered-demo-findings (PR #1), re-scan after fix
git diff --stat main...fix/vibered-demo-findings
```

## Findings

### VR-001 [Critical] Row-Level Security disabled on all tables
- **Category:** rls-firebase · **Evidence:** `examples/vulnerable-app/supabase/migrations/0001_init.sql:17-18` (`alter table profiles disable row level security;` same for `orders`); scanner: `scan_repo` → `rls_disabled` ×2 + `no_rls_enable_found`.
- **Proof:** schema ships with RLS off; the anon key is designed to be public, so any client can `select * from profiles` / `orders` (emails, order history). Fix verified in PR #1 (`0002_enable_rls.sql` adds owner-scoped policies; re-scan flags only the historical 0001 lines, which is expected in a migration chain).
- **Fix:** enable RLS + per-operation owner policies (`auth.uid() = user_id`).

### VR-002 [Critical] IDOR on `GET /api/users/[id]`
- **Category:** access-control · **Evidence:** `app/api/users/[id]/route.ts:6-14` — queries `profiles` by path id with **no ownership check**; any authenticated (or anonymous, given VR-001) caller gets any user's email/name/role.
- **Proof (code-verified + repro path):** `curl -H "Authorization: Bearer <user-A-token>" https://host/api/users/<user-B-id>` returns B's row; the handler never compares `params.id` to the caller's `auth.uid()`. (No live DB in the demo; the missing check is structural, not environmental.)
- **Fix:** authenticate, then 404 unless `params.id === user.id` (PR #1).

### VR-003 [High] Client-side-only admin guard
- **Category:** access-control · **Evidence:** `app/admin/page.tsx:9-12` — `localStorage.getItem("role") === "admin"` gates the admin UI; no server check anywhere.
- **Proof:** setting `localStorage.role="admin"` in devtools renders the admin page; the underlying data calls use the privileged client (see VR-004), not an admin API.
- **Fix:** server-side role check (`app/api/admin/check/route.ts`, PR #1); client guard retained as cosmetic only.

### VR-004 [Critical] Supabase service-role key shipped to the browser
- **Category:** secrets · **Evidence:** `lib/client.ts:6` — `NEXT_PUBLIC_SUPABASE_SERVICE_ROLE_KEY` in a `"use client"` module → inlined into the client bundle; `scan_repo` → `service_role_in_client`; `lib/server.ts` also uses service role for ordinary user requests.
- **Proof:** `grep` the built bundle for `service_role` → present; whoever opens devtools holds a full-privilege DB credential (bypasses RLS entirely, compounding VR-001).
- **Fix:** browser client uses the anon key only; service role restricted to server paths that truly need it (PR #1).

### VR-005 [Critical] SQL injection in search endpoint
- **Category:** injection · **Evidence:** `app/api/search/route.ts:8` — user input interpolated into a SQL string passed to `rpc("search_profiles_raw", { raw: \`...ILIKE '%${q}%'\` })`; `scan_repo` → `sql_string_interpolation`.
- **Proof (local replay of the exact construction):** input `%' OR '1'='1' -- ` yields
  `SELECT id, email, full_name FROM profiles WHERE full_name ILIKE '%%' OR '1'='1' -- %'`
  i.e. tautology — returns every row. (`node` replay script; the vulnerable app was not run against a live DB.)
- **Fix:** parameterise — PostgREST `.ilike()` filter with escaped wildcards (`%`, `_`, `\`) (PR #1).

### VR-006 [High] Secret committed to git history
- **Category:** secrets · **Evidence:** commit `6953b6d` adds `examples/vulnerable-app/.env`; removed in `2b16a6c` but **remains in history**. `scan_secrets(include_history=True)` → 2 hits: `generic_assignment` and `supabase_service_role` (values redacted; markers `…er…`, `…789`).
- **Proof:** `git log --all -- examples/vulnerable-app/.env` shows both commits; `git log -p` prints the secret lines.
- **Fix:** rotate both credentials (mandatory — history purge alone is insufficient); purge with `git filter-repo` only after owner decision; `.gitignore` now blocks `.env`. In this public demo repo the values are non-functional placeholders — kept in history intentionally as a training artifact. *Severity would be Critical for live keys.*

### VR-007 [High] Hallucinated dependency: `supabase-auth-helper-plus@^1.0.4`
- **Category:** dependencies · **Evidence:** `package.json`; `npm view supabase-auth-helper-plus` → **404 Not Found** (verified 2026-12-17); OSV query returned no data for it; imported at `lib/auth-helper.ts:2`.
- **Proof:** registry 404 (see scan output). This is the classic slopsquatting shape — if anyone published that name tomorrow, installs would pull attacker code.
- **Fix:** removed from dependencies; import deleted (PR #1). Legitimate alternative: `@supabase/auth-helpers-nextjs` or current `@supabase/ssr`.

### VR-008 [Critical] Stripe webhook processes unsigned events
- **Category:** payments-webhooks · **Evidence:** `app/api/webhooks/stripe/route.ts:4-12` — no `constructEvent`, no `Stripe-Signature` check, no raw-body handling; fulfills on any POST with `type: "checkout.session.completed"`.
- **Proof (handler replayed locally, minus framework stubs):**
  ```
  POST /api/webhooks/stripe  {"type":"checkout.session.completed","data":{"object":{"customer_email":"attacker@example.com","amount_total":1}}}
  → "Fulfilling order for attacker@example.com amount 1"
  → { received: true, fulfilled: true }   # HTTP 200, order fulfilled, $0 paid
  ```
- **Fix:** `stripe.webhooks.constructEvent(rawBody, sig, endpointSecret)`; 400 on failure; idempotent fulfilment keyed on event id (PR #1).

### VR-009 [High] `next@14.2.5` — 39 known advisories (OSV, 2026-12-17)
- **Category:** dependencies · **Evidence:** `scan_deps` → OSV `querybatch` returns 39 GHSA IDs for `next@14.2.5` (incl. GHSA-f82v-jwr5-mffw, GHSA-9g9p-9gw9-jx7f, GHSA-3g8h-86w9-wvmq…). Exact list in CI output; full list reproducible via `scan_deps`.
- **Proof:** OSV API response (dependency `next`, version `14.2.5`, `exists_on_registry: true`).
- **Fix:** `next` → `14.2.35` (latest 14.2.x at time of writing) in PR #1.

## Re-scan after fix (branch `fix/vibered-demo-findings`, PR #1)

| Check | Before | After |
|---|---|---|
| `scan_repo` | 6 findings (4 Critical/2 High: RLS×2, service-role-in-client, SQL interp, next_public_secret, no_rls_enable) | 2 findings — the two historical `disable row level security` lines in `0001_init.sql`, superseded by `0002_enable_rls.sql` |
| `scan_secrets` (worktree) | 0 | 0 |
| `scan_deps` | hallucinated pkg present; next flagged | 5 deps, 0 flagged |
| IDOR / webhook / admin guard | present | code-verified fixed in diff |
| Git-history secret | present | unchanged (by design; rotation + owner decision required) |

Residual risk & honesty note: the demo app was not deployed and no live DB was attacked; dynamic proofs beyond the local replays above are untested. Fixes are code-reviewed, not runtime-verified (no Supabase instance here). VR-006 requires a human decision (history rewrite = destructive). Passing this report means "likely issues found and fixed," **not** that the app is secure.

*Only run VibeRed against apps you own or have written permission to test.*
