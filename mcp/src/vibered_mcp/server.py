"""VibeRed FastMCP stdio server."""
from __future__ import annotations

from mcp.server.fastmcp import FastMCP

from . import checks, report

GUARD = "Only run against apps you own or have written permission to test."

mcp = FastMCP("vibered")


@mcp.tool()
def scan_secrets(path: str, include_history: bool = False) -> dict:
    """Scan a repo/directory for secrets (API keys, tokens, private keys) in worktree and optionally git history. Returns file:line evidence with redacted matches. Only run against apps you own or have written permission to test."""
    return checks.scan_secrets_impl(path, include_history=include_history)


@mcp.tool()
def scan_deps(path: str, online: bool = True) -> dict:
    """Parse package.json / requirements.txt; check OSV for known vulnerabilities and the npm registry for hallucinated (nonexistent) packages. Set online=false for offline manifest parsing only. Only run against apps you own or have written permission to test."""
    return checks.scan_deps_impl(path, online=online)


@mcp.tool()
def scan_repo(path: str) -> dict:
    """Heuristic scan for vibe-coded-app flaws: RLS disabled / permissive policies in SQL, open Firebase rules, service-role keys in client code, unsafe query patterns, tracked .env files, dangerouslySetInnerHTML. Only run against apps you own or have written permission to test."""
    return checks.scan_repo_impl(path)


@mcp.tool()
def get_report_template() -> str:
    """Return the VibeRed audit report Markdown template (findings with evidence, proof, fix, residual-risk section). Only run against apps you own or have written permission to test."""
    return report.REPORT_TEMPLATE


@mcp.tool()
def get_security_brief(app_type: str) -> dict:
    """Prioritised security brief for a stack (e.g. 'nextjs-supabase', 'nextjs-firebase', 'nextjs-stripe', 'ai-app', 'generic'). Returns top things to check first plus a 15-minute smoke test. Only run against apps you own or have written permission to test."""
    return report.brief_for(app_type)


def main() -> None:
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
