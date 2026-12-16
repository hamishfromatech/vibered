---
name: vibered-fix
description: Fix findings from a VibeRed audit — one finding per commit/PR, minimal diffs, verify by re-running the audit. Only run against code you own or have written permission to modify.
---

# vibered-fix

> **Only run against code you own or have written permission to modify.**

## Fix order

1. Critical first (exposed secrets → rotate + purge; RLS on; webhook signature verification; SQLi parameterisation).
2. High (access control scoping, service-role removal from client, dependency swaps).
3. Medium/Low (headers, rate limits, config hygiene).

## Per-finding loop

1. Restate finding + evidence (file:line).
2. Minimal fix following `references/<category>.md` fix pattern. No drive-by refactors.
3. Add/adjust a test or reproduction check where practical.
4. Re-run the relevant MCP check (`scan_secrets`, `scan_deps`, `scan_repo`) and the reproducible request — confirm the finding is gone and nothing else broke.
5. Commit: `fix(security): VR-XXX <short> — <one-line>`. PR body: finding, evidence, fix, verification.

## Standing rules

- Rotating a leaked key is mandatory even after purge — purged git history ≠ uncompromised key.
- Never weaken a check to make CI green (don't delete the failing assertion; fix the code).
- If a fix requires a design decision (e.g. RLS policy shape), present options and trade-offs; don't silently pick for the owner.
- After the last fix: full re-scan + updated report with residual risk. State plainly what is NOT fixed.
