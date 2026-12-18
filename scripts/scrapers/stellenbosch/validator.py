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
from scripts.scrapers.common.helpers import load_uni_data
from scripts.scrapers.stellenbosch.helpers import UNI_ID


def valid_percentage(value):
    return type(value) in (int, float) and 0 < value <= 100


def validate_sources_and_thresholds(data):
    errors = []
    for courses in data.values():
        for course in courses:
            name = course["course_name"]
            if not course.get("source_url", "").startswith("https://files.su.ac.za/"):
                errors.append(f"{name}: missing official source")

            average = course.get("nsc_average")
            upper = course.get("nsc_average_below")
            if average is not None and not valid_percentage(average):
                errors.append(f"{name}: invalid NSC average")
            if upper is not None and not (valid_percentage(average) and valid_percentage(upper) and average < upper):
                errors.append(f"{name}: invalid NSC average upper bound")
            if average is None and not (course.get("manual_review") or course.get("min_subjects")):
                errors.append(f"{name}: no NSC average, subject-count rule, or manual-review explanation")

            routes = course.get("requirement_routes", [])
            for route in routes:
                if not route.get("label") or not route.get("subjects"):
                    errors.append(f"{name}: alternative route has no label or requirements")
            requirements = course["required_subjects"] + [group for route in routes for group in route.get("subjects", [])]
            for group in requirements:
                for item in group if isinstance(group, list) else [group]:
                    minimum = item.get("percentage", "")
                    upper = item.get("below_percentage", 101)
                    if not (str(minimum).isdigit() and 0 < int(minimum) <= 100 and type(upper) is int
                            and int(minimum) < upper <= 101):
                        errors.append(f"{name}: invalid percentage range for {item.get('subject')}")
    return errors


def main() -> int:
    res = validate_university(UNI_ID)
    if "error" in res:
        print(f"{UNI_ID}: ERROR - {res['error']}")
        return 1

    res["errors"].extend(validate_sources_and_thresholds(load_uni_data(UNI_ID)))
    print(
        f"{UNI_ID:<14} | courses: {res['courses']:>4} | "
        f"no fixed average: {res['missing_score']:>3} | no subject rules: {res['missing_reqs']:>3} | "
        f"no lvl/pct: {res['reqs_missing_lvl_pct']:>3} | errors: {len(res['errors'])}"
    )
    for err in res["errors"]:
        print(f"  - {err}")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    sys.exit(main())
