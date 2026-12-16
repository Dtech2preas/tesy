#!/usr/bin/env python3
"""Band-preserving data normalizer for UCT (uct) course and admission requirements."""

import copy
import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import (
    LEVEL_TO_MIN_PERCENT,
    load_uni_data,
    percent_to_level,
    save_uni_data,
)
from scripts.scrapers.uct.helpers import UNI_ID, normalize_subject


def _normalize_req_item(item: dict) -> dict:
    subj = normalize_subject(item.get("subject", ""))
    lvl = str(item.get("level", "")).strip()
    pct = str(item.get("percentage", "")).strip()

    if pct:
        m = re.search(r"(\d{1,3})", pct)
        pct = m.group(1) if m else ""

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


def _normalize_req_list(reqs: list) -> list:
    cleaned = []
    for entry in reqs:
        if isinstance(entry, list):
            group = [_normalize_req_item(x) for x in entry if isinstance(x, dict)]
            if len(group) == 1:
                cleaned.append(group[0])
            elif len(group) > 1:
                cleaned.append(group)
        elif isinstance(entry, dict):
            cleaned.append(_normalize_req_item(entry))
    return cleaned


def scrape() -> dict:
    """Normalize UCT prospectus data while preserving FPS/WPS bands."""
    data = load_uni_data(UNI_ID)

    for faculty, courses in data.items():
        if not isinstance(courses, list):
            continue
        for course in courses:
            if isinstance(course.get("required_subjects"), list):
                course["required_subjects"] = _normalize_req_list(course["required_subjects"])

            bands = course.get("bands")
            if isinstance(bands, list):
                for band in bands:
                    if isinstance(band.get("required_subjects"), list):
                        band["required_subjects"] = _normalize_req_list(band["required_subjects"])

                if not course.get("required_subjects"):
                    for band in bands:
                        if band.get("required_subjects"):
                            course["required_subjects"] = copy.deepcopy(band["required_subjects"])
                            break

    return data


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
