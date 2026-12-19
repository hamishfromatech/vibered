# VibeRed

**Open-source security toolkit for vibe-coded apps.** Agent skills + a FastMCP server that scan LLM-generated / vibe-coded apps for the failure modes they actually ship with — exposed secrets, broken access control, missing RLS, unverified webhooks, hallucinated dependencies — and prove each finding with evidence.

> VibeRed reports **likely issues, not a guarantee of security**. Passing a VibeRed audit does not mean your app is secure. Only run VibeRed against apps you own or have written permission to test.

## Why

In audits of vibe-coded apps, **91% of 200 audited apps** had at least one security issue, and **65.8% of findings were Critical or High** (arXiv 2606.23130). LLM-generated code fails in predictable ways: secrets committed client-side, row-level security never enabled, IDOR on object routes, unverified payment webhooks. VibeRed turns those patterns into checks an agent can run and prove.

## What's in the box (v0.1)

- **Agent Skills** (`skills/`) — five skills for Claude Code / any Agent Skills-compatible harness: `vibered-audit`, `vibered-exploit`, `vibered-fix`, `vibered-guard`, `vibered-brief`.
- **FastMCP server** (`mcp/`) — `vibered-mcp`, a stdio MCP server with deterministic checkers: secret scanning, OSV dependency lookup, RLS/Firebase-rule heuristics, plus report/brief templates.
- **Check library** (`references/`) — twelve categories, each with: what it is · how to spot it · evidence to demand · fix pattern · default severity.
- **Deliberately vulnerable demo app** (`examples/vulnerable-app/`) — a Next.js + Supabase-shaped app with 8 seeded flaws, used to prove the toolchain end-to-end. See `examples/sample-report.md`.

## Install

### Skills

Copy the `skills/` folder into your agent's skills directory, e.g. for Claude Code:

```bash
git clone https://github.com/hamishfromatech/vibered.git
cp -R vibered/skills/* ~/.claude/skills/
```

### MCP server

```bash
cd vibered/mcp
uv run vibered-mcp            # stdio MCP server
```

or with uvx (from the repo checkout):

```bash
uvx --from ./mcp vibered-mcp
```

Client config example (Claude Code / any MCP client):

```json
{
  "mcpServers": {
    "vibered": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/vibered/mcp", "vibered-mcp"]
    }
  }
}
```

Then ask your agent: *"Audit this app with vibered-audit."*

Every skill and every MCP tool carries the same rule: **Only run against apps you own or have written permission to test.**

## Proof

`examples/sample-report.md` is a real report produced by running the audit pipeline against `examples/vulnerable-app/`. It shows ≥6 findings with file:line evidence, proof, and fix.

## What's next (not in v0.1)

- `npx vibered` CLI and a GitHub Action — planned for v0.2.
- Hosted/audit service — see the link at the bottom of this page.

## Safety & scope

- MIT + No Claude licensed (MITNC-1.0). No telemetry. Everything runs locally.
- VibeRed checks for **likely issues** — it is not a guarantee of security, and a clean report does not certify an app as safe.
- Offensive tooling (`vibered-exploit`) exists to prove findings in code you are authorised to test. Do not use it against systems you do not own or lack written permission to test.

## License

Dual-licensed by The A-Tech Corporation PTY LTD:

- **MIT + No Claude License (MITNC-1.0)** — free for individuals, solo founders, and businesses with less than USD $10M in total annual revenue. MIT-style permissive terms for everyone except **Anthropic, PBC** and its affiliates, who receive no license or rights of any kind — including no training, evaluation, or distillation. See [MITNC-1.0](https://github.com/the-shop/mitnc).
- **The A-Tech Corporation License** required for organizations with USD $10M or more in annual revenue deploying VibeRed across departments and users. Contact [The A-Tech Corporation](https://theatechcorporation.com).

See [LICENSE](LICENSE) for full terms.


---

Want a human audit of your vibe-coded app? Ask about the VibeRed audit — the paid tier this open-source project feeds (link published with the VibeRed site; ask the team).
