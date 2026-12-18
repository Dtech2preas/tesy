#!/usr/bin/env python3
"""Data loader for CPUT (cput) course and admission requirements.

Note: The legacy third-party scraper was disabled so it cannot overwrite the
validated dataset in universities/cput/data.json.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import load_uni_data
from scripts.scrapers.cput.helpers import UNI_ID


def scrape() -> dict:
    """Return the existing validated dataset without overwriting it."""
    return load_uni_data(UNI_ID)


if __name__ == "__main__":
    data = scrape()
    count = sum(len(courses) for courses in data.values() if isinstance(courses, list))
    print(
        f"{UNI_ID}: preserved {count} entries in "
        f"universities/{UNI_ID}/data.json (legacy third-party scraper disabled)."
    )
