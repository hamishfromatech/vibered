# vibered-mcp

Stdio MCP server for VibeRed — deterministic security checks for vibe-coded apps.

> Only run against apps you own or have written permission to test. Reports likely issues, not a guarantee of security.

## Install & run

```bash
cd mcp
uv sync
uv run vibered-mcp          # stdio server
uv run pytest               # tests
```

or straight from the repo root:

```bash
uvx --from ./mcp vibered-mcp
```

## MCP client config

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

## Tools

| Tool | What it does |
|---|---|
| `scan_secrets(path, include_history=false)` | Regex/entropy scan of tracked files (optionally git history) for keys, tokens, private keys. |
| `scan_deps(path, online=true)` | Parses package.json / requirements.txt, checks OSV for known vulns and npm registry existence (hallucination check). |
| `scan_repo(path)` | RLS/Firebase-rule heuristics, unsafe query patterns, service-role-in-client, tracked .env, dangerous config. |
| `get_report_template()` | Markdown audit report template. |
| `get_security_brief(app_type)` | Prioritised per-stack security brief. |

All tools run locally. `scan_deps` with `online=true` calls OSV (https://api.osv.dev) and the npm registry; set `online=false` to stay offline (manifest parsing only). No telemetry.
