# Dependencies & Hallucinated Packages

**What it is.** Vulnerable, outdated, or non-existent dependencies. Two sub-problems: (1) known CVEs in pinned versions; (2) **hallucinated packages** — LLM-invented package names that don't exist on the registry, or worse, exist because an attacker registered them ("slopsquatting").

**How to spot it.**
- `package.json`/`requirements.txt` deps with known CVEs (check via OSV — see `scan_deps`).
- Dependency names that 404 on the registry, or were published very recently by a fresh account with trivial content.
- Wildcard/`latest` ranges; lockfile missing or ignored.
- `postinstall` scripts in dependencies doing network calls.

**Evidence to demand.**
- For CVEs: package@version → OSV id(s) and severity.
- For hallucinations: the registry 404 (or suspicious-publish metadata) for the exact name in the manifest, and the file:line where it is imported.

**Fix pattern.** Pin and verify against the registry; remove or replace hallucinated/renamed packages; upgrade to patched versions; commit the lockfile; add `npm audit` / OSV scanning to CI; review `postinstall` scripts.

**Default severity: High** for fixable CVEs with public exploits; **Critical** for slopsquatted/malicious packages already installed.
