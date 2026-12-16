#!/usr/bin/env python3
"""Scraper for UMP (ump) course and admission requirements."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import extract_level_and_percentage, save_uni_data
from scripts.scrapers.ump.helpers import UNI_ID


def scrape() -> dict:
    """Scrape UMP prospectus data and return the faculty-grouped course dict."""
    raise NotImplementedError("Implement UMP scraper")


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
