# Secrets & Keys

**What it is.** Credentials committed to the repo or shipped to the browser: API keys, Stripe secret keys, service-role keys, JWT signing secrets, private keys, `.env` files tracked in git, secrets in git history.

**How to spot it.**
- Regex hits: `sk_live_`, `sk_test_`, `rk_live_`, `SUPABASE_SERVICE_ROLE`, `service_role`, `-----BEGIN (RSA|EC|OPENSSH|PGP) PRIVATE KEY-----`, `AIza[0-9A-Za-z_-]{35}`, `ghp_[A-Za-z0-9]{36}`, `xox[baprs]-`, generic `password|secret|api_key = "..."` assignments.
- `NEXT_PUBLIC_`-prefixed vars holding non-public values (Next.js inlines these into the client bundle).
- `.env`, `*.pem`, `*.p12`, `id_rsa` tracked in git (`git ls-files`).
- Secrets in git history even if since removed (`git log -p`, `git rev-list --all | xargs git grep`).

**Evidence to demand.**
- `file:line` (or commit hash + file) of the secret; first 4 + last 4 chars only — never print the full secret in a report.
- Proof of client exposure: value present in the built bundle or shipped JS (`grep -r "sk_live" .next/`).

**Fix pattern.** Rotate the secret immediately (treat as compromised), purge from history (`git filter-repo`) or accept rotation as sufficient, move to server-side env, add `.env*` to `.gitignore`, add `gitleaks`/`trufflehog` to CI. Client-side code may only hold truly public values (anon keys with RLS, publishable keys).

**Default severity: Critical** for live/service-role secrets; **High** for test keys and non-public-but-limited credentials.
