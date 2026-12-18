#!/usr/bin/env python3
"""Data loader for Stellenbosch (stellenbosch) course and admission requirements.

Note: universities/stellenbosch/data.json is sourced from Stellenbosch University's
official 2027 undergraduate prospectus, selection guides, and faculty yearbooks.
The legacy third-party scraper was disabled so it cannot overwrite the verified data.
"""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import load_uni_data
from scripts.scrapers.stellenbosch.helpers import UNI_ID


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
