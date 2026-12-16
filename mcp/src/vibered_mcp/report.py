"""Report template and stack briefs."""

GUARD = "Only run against apps you own or have written permission to test."

REPORT_TEMPLATE = """# VibeRed Audit — {app} @ {sha} — {date}

> VibeRed reports likely issues, not a guarantee of security.

**Scope & authorisation:** {scope}
**Stack:** {stack}
**Verdict:** {critical} Critical · {high} High · {medium} Medium · {low} Low

## Findings

### VR-001 [Critical] <title>
- **Category:** rls-firebase
- **Evidence:** `path/to/file.sql:12` (or request/response)
- **Proof:** <what was demonstrated, minimal reproducer>
- **Fix:** <pattern from references/<category>.md>
- **Reference:** references/rls-firebase.md

## Re-scan delta
<!-- After fixes: what cleared, what remains -->

## Residual risk & honesty note
<!-- What was NOT tested. What remains unverified. No guarantee language. -->
"""

BRIEFS = {
    "nextjs-supabase": [
        ("rls-firebase", "RLS off / `using (true)` — the #1 vibe-coded Supabase failure. Anon key ships publicly by design; security lives or dies in RLS."),
        ("secrets", "service_role key in the client bundle = full DB compromise. Check built JS and NEXT_PUBLIC_ vars."),
        ("access-control", "IDOR on /api/.../:id — scope every query to the caller or rely on RLS."),
        ("payments-webhooks", "Stripe webhook without constructEvent() verification — forged 'paid' events."),
        ("dependencies", "Hallucinated or vulnerable packages; no lockfile discipline."),
    ],
    "nextjs-firebase": [
        ("rls-firebase", "Firestore/Storage rules `allow read, write: if true` — the Firebase edition of missing RLS."),
        ("auth-sessions", "Client-only auth gates; verify ID tokens server-side on every protected route."),
        ("secrets", "Service account JSON committed or shipped; keep it server-only."),
        ("ai-endpoints", "LLM routes without quota/max-tokens — bill shock and prompt injection."),
        ("headers-cors", "Reflected-origin CORS with credentials."),
    ],
    "nextjs-stripe": [
        ("payments-webhooks", "Unverified webhook signature; client-trusted amounts."),
        ("secrets", "sk_live_ in client or git history."),
        ("access-control", "Fulfilment endpoints reachable without a verified payment."),
        ("rate-limits", "No limit on checkout/session creation — enumeration and abuse."),
        ("deploy-config", "Webhook signing secret in committed .env."),
    ],
    "ai-app": [
        ("ai-endpoints", "Prompt injection into tool-calling paths; no output sanitisation."),
        ("rate-limits", "Unbounded token spend per user/IP."),
        ("secrets", "Provider API keys reachable from the browser."),
        ("injection", "LLM-built SQL/shell — parameterise; never interpolate model output into queries."),
        ("endpoints-ssrf", "Tool-fetched URLs with no allow-list."),
    ],
    "generic": [
        ("secrets", "Committed credentials — check worktree, .env tracking, and git history."),
        ("access-control", "IDOR/BOLA on any object route."),
        ("dependencies", "Known-vulnerable and hallucinated packages."),
        ("deploy-config", "Debug mode, source maps, default secrets in production."),
        ("headers-cors", "Missing CSP/HSTS; credentialed CORS reflection."),
    ],
}


def brief_for(app_type: str) -> dict:
    key = app_type.strip().lower().replace("_", "-").replace(" ", "-")
    items = BRIEFS.get(key, BRIEFS["generic"])
    lines = [f"# VibeRed brief — {key}", "",
             "Likely issues, not a guarantee of security.",
             "Only run against apps you own or have written permission to test.", "",
             "## Check first, in order"]
    for i, (cat, why) in enumerate(items, 1):
        lines.append(f"{i}. **{cat}** — {why}")
    lines += ["", "## 15-minute smoke test",
              "1. `git ls-files | grep -E '^\\.env|\\.pem$|id_rsa'` — any hits?",
              "2. Grep the built client bundle for `sk_live_`, `service_role`, `AIza`.",
              "3. Hit one protected object route with a second account's id.",
              "4. POST an unsigned event to your webhook endpoint; expect 400, not 200.",
              "5. Run `scan_deps` and `scan_repo` from vibered-mcp."]
    return {"app_type": key, "brief": "\n".join(lines)}
