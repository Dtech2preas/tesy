#!/usr/bin/env python3
"""Data normalizer for UNIVEN (univen) course and admission requirements.

Note: UNIVEN is not listed on universityqualifications.co.za,
so this script normalizes the existing prospectus dataset in universities/univen/data.json.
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
from scripts.scrapers.univen.helpers import UNI_ID, normalize_subject


def _normalize_req_item(item: dict) -> dict:
    subj = normalize_subject(item.get("subject", ""))
    lvl = str(item.get("level", "")).strip()
    pct_raw = str(item.get("percentage", "")).strip()

    if lvl.lower() == "unspecified":
        lvl = ""
    if pct_raw.lower() == "unspecified":
        pct_raw = ""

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
    """Normalize UNIVEN prospectus data and return the faculty-grouped course dict."""
    data = load_uni_data(UNI_ID)

    for faculty, courses in data.items():
        if not isinstance(courses, list):
            continue
        for course in courses:
            reqs = course.get("required_subjects")
            if not isinstance(reqs, list):
                continue

            cleaned_reqs = []
            for entry in reqs:
                if isinstance(entry, list):
                    group = [_normalize_req_item(x) for x in entry if isinstance(x, dict)]
                    if len(group) == 1:
                        cleaned_reqs.append(group[0])
                    elif len(group) > 1:
                        cleaned_reqs.append(group)
                elif isinstance(entry, dict):
                    cleaned_reqs.append(_normalize_req_item(entry))
            course["required_subjects"] = cleaned_reqs

    return data


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
