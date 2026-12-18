#!/usr/bin/env python3
"""Data loader for UKZN (ukzn) course and admission requirements.

Note: universities/ukzn/data.json is verified against UKZN's official 2027
Undergraduate Prospectus. The legacy third-party scraper was disabled so it
cannot overwrite the verified data.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import load_uni_data
from scripts.scrapers.ukzn.helpers import UNI_ID


def scrape() -> dict:
    """Return the existing official-prospectus dataset without overwriting it."""
    return load_uni_data(UNI_ID)


if __name__ == "__main__":
    data = scrape()
    count = sum(len(courses) for courses in data.values() if isinstance(courses, list))
    print(
        f"{UNI_ID}: preserved {count} official-prospectus entries in "
        f"universities/{UNI_ID}/data.json (legacy third-party scraper disabled)."
    )
