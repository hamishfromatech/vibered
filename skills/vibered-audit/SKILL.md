---
name: vibered-audit
description: Audit a vibe-coded app for the failure modes LLMs actually ship — exposed secrets, broken access control, missing RLS, unverified webhooks, hallucinated deps. Produces an evidence-based report. Only run against apps you own or have written permission to test.
---

# vibered-audit

> **Only run against apps you own or have written permission to test.**

VibeRed audits report **likely issues, not a guarantee of security**. A clean report does not certify an app safe.

## Runbook

1. **Scope & authorisation.** Confirm target, written authorisation, and environment (local/staging preferred). Record the commit SHA audited.
2. **Inventory.** Framework, auth model, datastores (Supabase/Firebase/raw SQL), payment provider, AI features, deploy target. `git ls-files` for tracked secrets; `.env` hygiene.
3. **Static pass (fast).** Run the VibeRed MCP tools:
   - `scan_secrets(path)` — regex + entropy over tracked files (incl. history if asked).
   - `scan_deps(path)` — manifest parse + OSV lookup; flags hallucinated/unknown packages.
   - `scan_repo(path)` — RLS/Firebase rule heuristics, dangerous config, unsafe query patterns.
   - `get_security_brief(app_type)` — returns the prioritised brief for this stack.
4. **Manual pass by category** (see `references/`): auth-sessions, access-control, rls-firebase, secrets, injection, endpoints-ssrf, dependencies, payments-webhooks, headers-cors, rate-limits, ai-endpoints, deploy-config.
5. **Dynamic pass (authorised only).** Reproducible requests proving each finding. Keep payloads minimal and non-destructive.
6. **Report.** Use `get_report_template()`. Every finding: id, severity, category, evidence (`file:line` or request/response), proof, fix, reference link.
7. **Fix hand-off.** Produce fix branches/PRs (see `vibered-fix`). Re-scan after fixes; report residual risk honestly.

## Evidence rules

- No evidence, no finding. `file:line` or a reproducible request/response — always one or both.
- Redact secrets in reports: first 4 + last 4 chars max.
- Never print or exfiltrate real PII/credentials beyond what the proof requires.
- Severity from the category's default, adjusted only with written justification.

## Report skeleton

```
# VibeRed Audit — <app> @ <sha> — <date>
Scope & authorisation · Stack · Verdict (X Critical/High/Medium/Low)
## Findings
### VR-001 [Critical] <title>
- Category: rls-firebase · Evidence: <file:line / request> · Proof: <what happened> · Fix: <pattern> · Ref: references/rls-firebase.md
## Re-scan delta (if fixes applied) · ## Residual risk & honesty note
```

## Fix-PR format

One finding per commit where practical; PR title `fix(security): VR-XXX <short>`; body = finding + evidence + fix rationale + how verified; no unrelated changes.
