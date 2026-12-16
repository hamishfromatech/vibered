import asyncio
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from vibered_mcp import checks, report  # noqa: E402
from vibered_mcp import server  # noqa: E402

FIXTURE = Path(__file__).parent / "fixture_repo"


@pytest.fixture(autouse=True, scope="module")
def make_fixture():
    (FIXTURE / "supabase").mkdir(parents=True, exist_ok=True)
    (FIXTURE / "package.json").write_text(json.dumps({
        "name": "fixture", "dependencies": {"next": "14.2.5", "totally-not-a-real-pkg-zzz-123": "1.0.0"}}))
    (FIXTURE / "supabase" / "001_init.sql").write_text(
        "create table profiles (id uuid primary key, bio text);\n"
        "alter table profiles disable row level security;\n")
    (FIXTURE / "leak.ts").write_text('const key = "AKIAIOSFODNN7EXAMPLE";\n')
    yield
    import shutil
    shutil.rmtree(FIXTURE, ignore_errors=True)


def test_scan_secrets_finds_aws_key():
    out = checks.scan_secrets_impl(str(FIXTURE))
    kinds = {f["kind"] for f in out["findings"]}
    assert "aws_access_key_id" in kinds
    assert all("AKIAIOSFODNN7EXAMPLE" not in f["match"] for f in out["findings"])


def test_scan_repo_flags_rls_disabled():
    out = checks.scan_repo_impl(str(FIXTURE))
    rules = {f["rule"] for f in out["findings"]}
    assert "rls_disabled" in rules


def test_scan_deps_offline_parses_manifest():
    out = checks.scan_deps_impl(str(FIXTURE), online=False)
    names = {d["name"] for d in out["dependencies"]}
    assert {"next", "totally-not-a-real-pkg-zzz-123"} <= names


def test_report_template_and_brief():
    t = report.REPORT_TEMPLATE
    assert "Residual risk" in t and "evidence" in t.lower()
    b = report.brief_for("nextjs-supabase")
    assert "rls-firebase" in b["brief"]


def test_mcp_lists_all_tools():
    tools = asyncio.run(server.mcp.list_tools())
    names = {t.name for t in tools}
    assert {"scan_secrets", "scan_deps", "scan_repo",
            "get_report_template", "get_security_brief"} <= names
    for t in tools:
        assert "written permission to test" in (t.description or "")
