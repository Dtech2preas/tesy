#!/usr/bin/env python3
"""Schema and data-quality validator for university data.json files.

Usage:
    python3 scripts/scrapers/common/schema_validator.py            # Validate all universities
    python3 scripts/scrapers/common/schema_validator.py uj ufh     # Validate specific universities
"""

import argparse
import json
import sys
from pathlib import Path

from helpers import UNIVERSITIES_DIR


def validate_university(uni_id: str) -> dict:
    data_path = UNIVERSITIES_DIR / uni_id / "data.json"
    if not data_path.exists():
        return {"uni": uni_id, "error": f"Missing {data_path}"}

    with open(data_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    total_courses = 0
    missing_score = 0
    missing_reqs = 0
    reqs_missing_level_and_pct = 0
    errors = []

    for faculty, courses in data.items():
        if not isinstance(courses, list):
            errors.append(f"Faculty '{faculty}' is not a list")
            continue

        for idx, course in enumerate(courses):
            total_courses += 1
            name = course.get("course_name", f"<unnamed #{idx}>")
            if not course.get("course_name"):
                errors.append(f"{faculty}[{idx}]: missing course_name")

            has_score = any(
                course.get(k) for k in ("aps", "fps", "aps_range", "min_aps", "bands", "aps_by_subject", "nsc_average")
            )
            if not has_score:
                missing_score += 1

            reqs = course.get("required_subjects")
            routes = course.get("requirement_routes", [])
            if not reqs and not routes and not course.get("min_subjects"):
                missing_reqs += 1
            subject_groups = [reqs] + [route.get("subjects") for route in routes]
            for group in subject_groups:
                if not isinstance(group, list):
                    continue
                for r in group:
                    items = r if isinstance(r, list) else [r]
                    for item in items:
                        if isinstance(item, dict):
                            if not item.get("subject"):
                                errors.append(f"{name}: requirement missing 'subject'")
                            if not item.get("level") and not item.get("percentage"):
                                reqs_missing_level_and_pct += 1

    return {
        "uni": uni_id,
        "courses": total_courses,
        "missing_score": missing_score,
        "missing_reqs": missing_reqs,
        "reqs_missing_lvl_pct": reqs_missing_level_and_pct,
        "errors": errors,
    }


def main():
    parser = argparse.ArgumentParser(description="Validate university data.json files")
    parser.add_argument("unis", nargs="*", help="University IDs to validate (default: all)")
    args = parser.parse_args()

    uni_ids = args.unis or sorted(
        p.name for p in UNIVERSITIES_DIR.iterdir() if p.is_dir() and (p / "data.json").exists()
    )

    print(
        f"{'UNI':<14} | {'COURSES':>7} | {'NO SCORE':>8} | {'NO REQS':>7} | {'NO LVL/PCT':>10} | {'ERRORS':>6}"
    )
    print("-" * 68)

    total_errors = 0
    for uni_id in uni_ids:
        res = validate_university(uni_id)
        if "error" in res:
            print(f"{uni_id:<14} | ERROR: {res['error']}")
            total_errors += 1
            continue

        err_count = len(res["errors"])
        total_errors += err_count
        print(
            f"{uni_id:<14} | {res['courses']:>7} | {res['missing_score']:>8} | "
            f"{res['missing_reqs']:>7} | {res['reqs_missing_lvl_pct']:>10} | {err_count:>6}"
        )

    sys.exit(1 if total_errors > 0 else 0)


if __name__ == "__main__":
    main()
