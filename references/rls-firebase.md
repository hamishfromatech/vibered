# Row-Level Security & Firebase Rules

**What it is.** Supabase/Postgres RLS disabled or permissive (`using (true)`), or Firebase/Firestore/Storage rules left as `allow read, write: if true` / test-mode defaults, while the anon key ships to the browser.

**How to spot it.**
- Migrations/SQL with `alter table ... disable row level security` or no `enable row level security` at all on user-data tables.
- Policies `using (true)` / `with check (true)`.
- `firestore.rules` / `storage.rules` containing `allow read, write: if true;` or `if request.auth != null` with no per-document ownership check.
- Anon/public key used client-side (expected) **combined with** absent server-side enforcement (the bug).
- Service-role key present anywhere in client bundles (see secrets).

**Evidence to demand.**
- The rules/policy file with line numbers (mcp `scan_repo` flags these).
- A query using only the anon key that returns rows it should not see (reproducible request).

**Fix pattern.** `alter table t enable row level security;` plus per-operation policies (`using (auth.uid() = user_id)`); Firebase: `allow read, write: if request.auth != null && request.auth.uid == resource.data.owner;`. Service role stays server-side only. Re-verify with the anon key after the change.

**Default severity: Critical** — anon-key access to all rows is full data compromise.
