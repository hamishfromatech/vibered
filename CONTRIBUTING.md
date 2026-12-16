# Contributing to VibeRed

Thanks for helping make vibe-coded apps safer.

## Ground rules

- **Authorisation first.** Contributions must not add tooling designed to attack systems you do not own. Exploit content is for proving findings in authorised tests only.
- **No telemetry.** VibeRed runs fully locally. Do not add analytics, phone-home, or network calls beyond the documented OSV lookup in `scan_deps` (and keep it opt-in/disable-able).
- **Evidence or it didn't happen.** New checks must state: what they detect, where, and what evidence they demand.
- **No guarantee language.** Never write that VibeRed "secures" or "certifies" an app. It reports likely issues.

## Development

```bash
cd mcp
uv sync
uv run pytest
```

## Adding a reference category

Create `references/<category>.md` with the five sections: what it is · how to spot it · evidence to demand · fix pattern · default severity.

## Adding a check to the MCP server

1. Implement a deterministic check in `mcp/src/vibered_mcp/checks.py` (or a new module).
2. Expose it via `@mcp.tool()` in `server.py`.
3. Add a test in `mcp/tests/test_tools.py` that calls the tool and asserts on real output.
4. Every tool description must include: "Only run against apps you own or have written permission to test."

## Pull requests

- Keep PRs scoped. One check or one category per PR.
- Update `examples/sample-report.md` if you change check behaviour.
