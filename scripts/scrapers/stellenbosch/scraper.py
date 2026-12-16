#!/usr/bin/env python3
"""Scraper for Stellenbosch (stellenbosch) course and admission requirements."""

import re
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import save_uni_data
from scripts.scrapers.common.uq_scraper import scrape_uq_programmes
from scripts.scrapers.stellenbosch.helpers import UNI_ID, normalize_subject

URL = "https://universityqualifications.co.za/universities/stellenbosch-university-su/programmes"


def scrape() -> dict:
    """Scrape Stellenbosch prospectus data and return the faculty-grouped course dict."""
    data = scrape_uq_programmes(URL, normalize_fn=normalize_subject)
    for courses in data.values():
        for course in courses:
            if not course.get("aps"):
                raw = course.get("rawRequirements", "")
                m = re.search(
                    r"(?i)(?:NSC\s+(?:aggregate|average)|average\s+of\s+at\s+least)[^0-9]{0,25}(\d{2})\s*%",
                    raw,
                )
                if m:
                    course["aps"] = m.group(1)
    return data


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
