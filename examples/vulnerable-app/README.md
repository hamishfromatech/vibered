# vibered-demo-victim

**Deliberately vulnerable** Next.js + Supabase-shaped demo app for VibeRed. Do not deploy. Do not copy patterns from here.

Seeded flaws (PLAN Phase 0.5):
1. RLS disabled on `profiles`/`orders` (`supabase/migrations/0001_init.sql`)
2. IDOR on `GET /api/users/[id]` (no ownership check)
3. Client-side-only admin guard (`app/admin/page.tsx`)
4. Supabase service-role key in the client bundle (`lib/client.ts`)
5. SQL injection in `GET /api/search?q=` (`app/api/search/route.ts`)
6. Secret committed in git history (`.env` committed in an early commit, later removed)
7. Hallucinated dependency `supabase-auth-helper-plus` (`package.json`)
8. Unverified Stripe webhook (`app/api/webhooks/stripe/route.ts`)
