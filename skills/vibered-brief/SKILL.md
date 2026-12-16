---
name: vibered-brief
description: Generate a stack-specific security brief for a vibe-coded app (Next.js+Supabase, Firebase, Stripe, AI features) — what to check first and why. Only run against apps you own or have written permission to test.
---

# vibered-brief

> **Only run against apps you own or have written permission to test.**

Produces a prioritised pre-audit brief so a founder/dev knows exactly where their app is likely to bleed.

## Inputs

- Stack (e.g. `nextjs-supabase`, `nextjs-firebase`, `nextjs-stripe`, `ai-app`, or free text)
- Optional: deploy target, auth provider, whether AI features are present

## Procedure

1. Call `get_security_brief(app_type)` on the VibeRed MCP server (or follow the category order below if offline).
2. Tailor with 3–5 questions: auth provider? payments? AI calls? multi-tenant data? deploy target?
3. Output, in this shape:
   - **Top 5 things to check first** (stack-specific, from `references/`)
   - **Why these bite vibe-coded apps** (one line each)
   - **15-minute smoke test** (concrete requests/commands)
   - **What this brief is not**: a guarantee — likely issues, not a guarantee of security; for a real assessment use `vibered-audit`.

## Default priority order (when unsure)

1. secrets (client bundle + git history) → 2. rls-firebase → 3. access-control (IDOR) → 4. payments-webhooks → 5. dependencies (hallucinated/CVE) → 6. injection → rest per stack.
