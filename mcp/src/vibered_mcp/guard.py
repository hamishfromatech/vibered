"""Pre-commit/CI guard: exits 1 on Critical/High findings."""
import sys
from . import checks


def main() -> int:
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    secrets = checks.scan_secrets_impl(path)
    repo = checks.scan_repo_impl(path)
    bad = [f for f in secrets["findings"]] + [f for f in repo["findings"]
                                              if f.get("severity") in ("Critical", "High")]
    for f in bad:
        print(f"BLOCK {f.get('severity', 'High')} {f.get('kind') or f.get('rule')} "
              f"{f.get('file')}:{f.get('line') or '-'} {f.get('match') or f.get('excerpt')}")
    print(f"vibered-guard: {len(bad)} blocking finding(s)")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
