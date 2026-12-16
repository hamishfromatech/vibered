"""Deterministic checks for VibeRed. No LLM calls; pure pattern work."""
from __future__ import annotations

import json
import os
import re
import subprocess
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", ".next", "dist", "build", ".venv", "__pycache__", ".turbo"}
TEXT_MAX = 1_000_000

SECRET_PATTERNS = [
    ("aws_access_key_id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("stripe_secret_key", re.compile(r"\b[sr]k_(live|test)_[0-9A-Za-z]{8,}\b")),
    ("stripe_webhook_secret", re.compile(r"\bwhsec_[0-9A-Za-z]{8,}\b")),
    ("supabase_service_role", re.compile(r"(?i)service[_-]?role[\"']?\s*[:=]\s*[\"'][^\"']{10,}")),
    ("private_key_block", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |PGP )?PRIVATE KEY-----")),
    ("google_api_key", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{10,}\b")),
    ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{5,}\b")),
    ("generic_assignment", re.compile(
        r"(?i)(api[_-]?key|secret|password|passwd|client[_-]?secret)\s*[:=]\s*[\"'][^\"'\s]{8,}[\"']")),
]


def _redact(m: str) -> str:
    if len(m) <= 12:
        return m[:2] + "…" + m[-2:]
    return m[:4] + "…" + m[-4:]


def _iter_text_files(root: Path):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            p = Path(dirpath) / name
            try:
                if p.stat().st_size > TEXT_MAX:
                    continue
                with open(p, "r", errors="ignore") as f:
                    yield p, f.read()
            except (OSError, UnicodeError):
                continue


def _git_history_added_lines(root: Path, max_bytes: int = 20_000_000):
    try:
        out = subprocess.run(
            ["git", "-C", str(root), "log", "-p", "--all", "--unified=0"],
            capture_output=True, text=True, timeout=60,
        ).stdout
    except Exception:
        return
    current_file = None
    for line in out.splitlines():
        if line.startswith("+++ b/"):
            current_file = line[6:]
        elif line.startswith("+") and not line.startswith("+++"):
            yield current_file or "?", line[1:]


def scan_secrets_impl(path: str, include_history: bool = False) -> dict:
    root = Path(path).resolve()
    findings = []
    for p, text in _iter_text_files(root):
        for i, line in enumerate(text.splitlines(), 1):
            for kind, rx in SECRET_PATTERNS:
                for m in rx.finditer(line):
                    findings.append({
                        "kind": kind, "file": str(p.relative_to(root)), "line": i,
                        "match": _redact(m.group(0)), "source": "worktree",
                    })
    git_root = root
    try:
        git_root = Path(subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                                       capture_output=True, text=True, check=True).stdout.strip())
    except Exception:
        git_root = None
    if include_history and git_root is not None:
        prefix = str(root.relative_to(git_root))
        prefix = "" if prefix == "." else prefix + "/"
        for fname, line in _git_history_added_lines(git_root):
            if prefix and not fname.startswith(prefix.rstrip("/") + "/") and fname != prefix.rstrip("/"):
                continue
            for kind, rx in SECRET_PATTERNS:
                for m in rx.finditer(line):
                    findings.append({
                        "kind": kind, "file": fname, "line": None,
                        "match": _redact(m.group(0)), "source": "git-history",
                    })
    # de-dup identical (kind, file, match)
    seen, unique = set(), []
    for f in findings:
        key = (f["kind"], f["file"], f["match"])
        if key not in seen:
            seen.add(key)
            unique.append(f)
    return {"path": str(root), "include_history": include_history,
            "finding_count": len(unique), "findings": unique}


def parse_manifests(root: Path) -> list[dict]:
    deps = []
    for pj in root.rglob("package.json"):
        if any(part in SKIP_DIRS for part in pj.parts):
            continue
        try:
            data = json.loads(pj.read_text())
        except Exception:
            continue
        for section in ("dependencies", "devDependencies", "peerDependencies"):
            for name, ver in (data.get(section) or {}).items():
                deps.append({"name": name, "version": str(ver).lstrip("^~>=< "),
                             "ecosystem": "npm", "manifest": str(pj.relative_to(root))})
    for req in root.rglob("requirements*.txt"):
        if any(part in SKIP_DIRS for part in req.parts):
            continue
        for raw in req.read_text().splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            m = re.match(r"^([A-Za-z0-9_.\-]+)\s*==\s*([A-Za-z0-9_.\-+]+)", line)
            if m:
                deps.append({"name": m.group(1), "version": m.group(2),
                             "ecosystem": "PyPI", "manifest": str(req.relative_to(root))})
    return deps


def _osv_querybatch(deps: list[dict], timeout: float = 20.0):
    import httpx
    queries = [{"package": {"name": d["name"], "ecosystem": d["ecosystem"]},
                "version": d["version"]} for d in deps]
    with httpx.Client(timeout=timeout) as client:
        r = client.post("https://api.osv.dev/v1/querybatch", json={"queries": queries})
        r.raise_for_status()
        return r.json().get("results", [])


def _npm_exists(name: str, timeout: float = 10.0):
    import httpx
    with httpx.Client(timeout=timeout, follow_redirects=True) as client:
        r = client.get(f"https://registry.npmjs.org/{name}")
        if r.status_code == 404:
            return False
        if r.status_code == 200:
            return True
        return None  # unknown


def scan_deps_impl(path: str, online: bool = True) -> dict:
    root = Path(path).resolve()
    deps = parse_manifests(root)
    out = []
    osv_error = None
    results = []
    if online and deps:
        try:
            results = _osv_querybatch(deps)
        except Exception as e:  # network down — report, don't crash
            osv_error = f"{type(e).__name__}: {e}"
    for i, d in enumerate(deps):
        entry = dict(d)
        entry["vulnerabilities"] = []
        entry["exists_on_registry"] = None
        if online and not osv_error:
            vulns = (results[i].get("vulns") if i < len(results) else None) or []
            entry["vulnerabilities"] = [v.get("id") for v in vulns]
        if online and d["ecosystem"] == "npm":
            try:
                entry["exists_on_registry"] = _npm_exists(d["name"])
            except Exception:
                entry["exists_on_registry"] = None
        out.append(entry)
    suspect = [e["name"] for e in out if e["exists_on_registry"] is False]
    vuln = [e["name"] for e in out if e["vulnerabilities"]]
    return {"path": str(root), "online": online, "dependency_count": len(out),
            "vulnerable": vuln, "not_on_registry": suspect,
            "osv_error": osv_error, "dependencies": out}


RLS_DISABLE = re.compile(r"disable\s+row\s+level\s+security", re.I)
RLS_ENABLE = re.compile(r"enable\s+row\s+level\s+security", re.I)
POLICY_TRUE = re.compile(r"(using|with\s+check)\s*\(\s*true\s*\)", re.I)
FIREBASE_OPEN = re.compile(r"allow\s+(read|write|read,\s*write)\s*:\s*if\s+(true|request\.auth\s*!=\s*null)\s*;", re.I)
SERVICE_ROLE_CLIENT = re.compile(r"(SUPABASE_SERVICE_ROLE|service_role)", re.I)
UNSAFE_SQL = [
    ("sql_string_interpolation", re.compile(r"(SELECT|INSERT|UPDATE|DELETE)[^`]{0,200}\$\{", re.I)),
    ("queryraw_unsafe", re.compile(r"queryRawUnsafe|executeRawUnsafe")),
    ("template_interpolated_query", re.compile(r"(query|execute)\s*\(\s*`[^`]*\$\{")),
    ("knex_raw_interp", re.compile(r"knex\.raw\([^)]*\+")),
]
NEXT_PUBLIC_SECRET = re.compile(r"NEXT_PUBLIC_[A-Za-z0-9_]*(SECRET|SERVICE_ROLE|PRIVATE|PASSWORD)[A-Za-z0-9_]*", re.I)
DANGEROUS_HTML = re.compile(r"dangerouslySetInnerHTML")


def scan_repo_impl(path: str) -> dict:
    root = Path(path).resolve()
    findings = []
    sql_files_with_tables = 0
    rls_enabled_files = 0
    for p, text in _iter_text_files(root):
        rel = str(p.relative_to(root))
        suffix = p.suffix.lower()
        lines = text.splitlines()

        def add(rule, line_no, excerpt, severity):
            findings.append({"rule": rule, "file": rel, "line": line_no,
                             "excerpt": excerpt.strip()[:200], "severity": severity})

        if suffix in (".sql",):
            if re.search(r"create\s+table", text, re.I):
                sql_files_with_tables += 1
            if RLS_ENABLE.search(text):
                rls_enabled_files += 1
            for i, line in enumerate(lines, 1):
                if RLS_DISABLE.search(line):
                    add("rls_disabled", i, line, "Critical")
                if POLICY_TRUE.search(line):
                    add("rls_policy_allows_all", i, line, "Critical")
        if suffix == ".rules" or p.name.endswith(".rules"):
            for i, line in enumerate(lines, 1):
                if FIREBASE_OPEN.search(line):
                    add("firebase_rules_open", i, line, "Critical")
        if suffix in (".ts", ".tsx", ".js", ".jsx", ".mjs"):
            in_client = ('"use client"' in text[:300] or "'use client'" in text[:300]
                         or "src/components" in rel)
            for i, line in enumerate(lines, 1):
                if SERVICE_ROLE_CLIENT.search(line) and in_client:
                    add("service_role_in_client", i, line, "Critical")
                for rule, rx in UNSAFE_SQL:
                    if rx.search(line):
                        add(rule, i, line, "High")
                if NEXT_PUBLIC_SECRET.search(line):
                    add("next_public_secret_name", i, line, "High")
                if DANGEROUS_HTML.search(line):
                    add("dangerously_set_inner_html", i, line, "Medium")

    # .env tracked in git
    try:
        tracked = subprocess.run(["git", "-C", str(root), "ls-files"],
                                 capture_output=True, text=True, timeout=30).stdout.splitlines()
        for f in tracked:
            base = os.path.basename(f)
            if (re.match(r"^\.env($|\.)", base) and base not in (".env.example", ".env.sample", ".env.template")) \
                    or base.endswith((".pem", ".p12", ".key")) or base == "id_rsa":
                findings.append({"rule": "sensitive_file_tracked", "file": f, "line": None,
                                 "excerpt": f, "severity": "High"})
    except Exception:
        pass

    if sql_files_with_tables and rls_enabled_files == 0:
        findings.append({"rule": "no_rls_enable_found", "file": "(migrations)", "line": None,
                         "excerpt": "CREATE TABLE present but no ENABLE ROW LEVEL SECURITY found",
                         "severity": "Critical"})

    by_sev = {}
    for f in findings:
        by_sev[f["severity"]] = by_sev.get(f["severity"], 0) + 1
    return {"path": str(root), "finding_count": len(findings),
            "by_severity": by_sev, "findings": findings}
