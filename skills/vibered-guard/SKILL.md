---
name: vibered-guard
description: Pre-commit / pre-merge guard for vibe-coded apps — fast deterministic checks (secrets, deps, RLS heuristics) to stop the classic mistakes before they land. Only run against code you own or have written permission to test.
---

# vibered-guard

> **Only run against code you own or have written permission to test.**

Fast gate for local dev, pre-commit, and CI. Guards catch the cheap mistakes; `vibered-audit` does the deep pass.

## Run

1. `scan_secrets(repo_path)` — any hit blocks the commit (rotate, don't just delete).
2. `scan_deps(repo_path)` — new/changed deps checked against OSV; unknown/hallucinated names flagged by default.
3. `scan_repo(repo_path)` — RLS disabled, `allow ... if true`, service-role in client paths, unsafe query patterns, `.env` tracked.
4. Diff hygiene: no `.env*`, `*.pem`, `id_rsa` in the staged set; no `NEXT_PUBLIC_` vars holding non-public values.

## Severity handling

- Any Critical/High hit → block with the evidence printed.
- Medium → warn loudly, allow with an explicit note.
- Never auto-fix secrets by deleting them — rotation is a human action.

## Install as pre-commit (example)

```yaml
- repo: local
  hooks:
    - id: vibered-guard
      name: vibered-guard
      entry: uv run --directory /path/to/vibered/mcp python -m vibered_mcp.guard
      language: system
      pass_filenames: false
```

(Or wire the three MCP tools into your CI step of choice.)
