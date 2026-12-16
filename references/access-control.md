# Access Control — IDOR / BOLA

**What it is.** Insecure Direct Object Reference / Broken Object Level Authorization: an endpoint takes an object id (`/api/users/:id`, `?order_id=`) and returns/mutates it without verifying the caller owns or may access that object.

**How to spot it.**
- Route handlers that read `params.id` / query ids and query the DB directly with no `WHERE user_id = auth.uid`-style scoping.
- Supabase/Postgres queries with the service role (bypasses RLS) keyed only on the object id.
- Sequential/guessable ids and no ownership join.
- "Admin" endpoints guarded only by a client-side flag or a `role` claim the server never re-checks.

**Evidence to demand.**
- Two accounts A and B; as A, request B's object by id. Capture request + response (status, body proving the leak).
- File:line of the unscoped query and of the missing ownership check.

**Fix pattern.** Authorise on every object access server-side: scope queries to the caller (`WHERE id = $1 AND owner_id = $2`), or enforce RLS so the DB does it; deny by default; return 404 (not 403) for foreign objects where appropriate.

**Default severity: Critical** when it exposes other users' data; **High** otherwise.
