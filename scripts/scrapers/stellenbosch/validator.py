#!/usr/bin/env python3
"""Schema and data-quality validator for STELLENBOSCH (stellenbosch)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
COMMON_DIR = ROOT_DIR / "scripts" / "scrapers" / "common"
for p in (ROOT_DIR, COMMON_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from scripts.scrapers.common.schema_validator import validate_university
from scripts.scrapers.stellenbosch.helpers import UNI_ID


def main() -> int:
    res = validate_university(UNI_ID)
    if "error" in res:
        print(f"{UNI_ID}: ERROR - {res['error']}")
        return 1

    print(
        f"{UNI_ID:<14} | courses: {res['courses']:>4} | "
        f"no score: {res['missing_score']:>3} | no reqs: {res['missing_reqs']:>3} | "
        f"no lvl/pct: {res['reqs_missing_lvl_pct']:>3} | errors: {len(res['errors'])}"
    )
    for err in res["errors"]:
        print(f"  - {err}")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
