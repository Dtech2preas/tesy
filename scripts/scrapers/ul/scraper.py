#!/usr/bin/env python3
"""Data normalizer for UL (ul) course and admission requirements.

Note: universityqualifications.co.za currently lists 0 programmes for UL,
so this script normalizes the existing prospectus dataset in universities/ul/data.json.
"""

import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import (
    LEVEL_TO_MIN_PERCENT,
    extract_level_and_percentage,
    load_uni_data,
    percent_to_level,
    save_uni_data,
)
from scripts.scrapers.ul.helpers import UNI_ID, normalize_subject


def _clean_course_name(name: str) -> str:
    name = " ".join(name.split())
    name = name.replace("Educ ation", "Education").replace("Sen ior", "Senior")
    return name


def _normalize_req_item(item: dict) -> dict | None:
    subj = normalize_subject(item.get("subject", ""))
    lvl = str(item.get("level", "")).strip()
    pct_raw = str(item.get("percentage", "")).strip()

    if subj.lower() == "additional subjects" and not lvl and not pct_raw:
        return None

    pct = ""
    if pct_raw:
        _, pct = extract_level_and_percentage(pct_raw)
        if not pct:
            m = re.search(r"(\d{1,3})", pct_raw)
            if m:
                pct = m.group(1)

    if not lvl and pct:
        lvl = percent_to_level(int(pct))
    if not pct and lvl in LEVEL_TO_MIN_PERCENT:
        pct = LEVEL_TO_MIN_PERCENT[lvl]

    out = {"subject": subj}
    if lvl:
        out["level"] = lvl
    if pct:
        out["percentage"] = pct
    return out


def scrape() -> dict:
    """Normalize UL prospectus data and return the faculty-grouped course dict."""
    data = load_uni_data(UNI_ID)

    for faculty, courses in data.items():
        if not isinstance(courses, list):
            continue
        for course in courses:
            if course.get("course_name"):
                course["course_name"] = _clean_course_name(course["course_name"])

            reqs = course.get("required_subjects")
            if not isinstance(reqs, list):
                continue

            cleaned_reqs = []
            for entry in reqs:
                if isinstance(entry, list):
                    group = [r for r in (_normalize_req_item(x) for x in entry if isinstance(x, dict)) if r]
                    if len(group) == 1:
                        cleaned_reqs.append(group[0])
                    elif len(group) > 1:
                        cleaned_reqs.append(group)
                elif isinstance(entry, dict):
                    norm = _normalize_req_item(entry)
                    if norm:
                        cleaned_reqs.append(norm)
            course["required_subjects"] = cleaned_reqs

    return data


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
