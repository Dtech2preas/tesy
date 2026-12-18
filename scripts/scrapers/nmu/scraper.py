#!/usr/bin/env python3
"""Data loader for NMU (nmu) course and admission requirements.

Note: universities/nmu/data.json is sourced from Nelson Mandela University's
2027 Undergraduate Guide. No third-party scraper is enabled.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import load_uni_data
from scripts.scrapers.nmu.helpers import UNI_ID


def scrape() -> dict:
    """Return the existing official-prospectus dataset without overwriting it."""
    return load_uni_data(UNI_ID)


if __name__ == "__main__":
    data = scrape()
    count = sum(len(courses) for courses in data.values() if isinstance(courses, list))
    print(f"{UNI_ID}: preserved {count} entries in universities/{UNI_ID}/data.json.")
