# How VibeRed works

1. **Skills** (`skills/`) teach an Agent-Skills-compatible harness the audit runbook, evidence rules, report format, fix-PR format, and guard/brief flows.
2. **Checks** (`mcp/`) do the deterministic work so the agent doesn't eyeball regexes: secret scanning (worktree + git history), dependency/OSV lookup + hallucination check, RLS/Firebase/unsafe-query heuristics.
3. **References** (`references/`) are the knowledge base the agent cites in reports.
4. **Demo** (`examples/vulnerable-app/`) is a deliberately broken app used to prove the pipeline; `examples/sample-report.md` is the output of an actual run against it.

Everything runs locally. The only network calls are OSV (`api.osv.dev`) and the npm registry during `scan_deps(online=true)`. No telemetry. No guarantees — these are likely issues, not a certification.
