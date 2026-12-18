#!/usr/bin/env python3
"""Validator for NMU (nmu) course and admission requirements."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.schema_validator import validate_university
from scripts.scrapers.nmu.helpers import UNI_ID


def main() -> int:
    res = validate_university(UNI_ID)
    print(
        f"{res['uni']:<14} | courses: {res['courses']:>4} | "
        f"no score: {res['missing_score']:>3} | no reqs: {res['missing_reqs']:>3} | "
        f"no lvl/pct: {res['missing_lvl_pct']:>3} | errors: {len(res['errors'])}"
    )
    for err in res["errors"]:
        print(f"  ERROR: {err}")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
