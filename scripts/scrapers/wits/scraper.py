#!/usr/bin/env python3
"""Scraper for Wits (wits) course and admission requirements."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import save_uni_data
from scripts.scrapers.common.uq_scraper import scrape_uq_programmes
from scripts.scrapers.wits.helpers import UNI_ID, normalize_subject

URL = "https://universityqualifications.co.za/universities/university-of-the-witwatersrand/programmes"


def scrape() -> dict:
    """Scrape Wits prospectus data and return the faculty-grouped course dict."""
    return scrape_uq_programmes(URL, normalize_fn=normalize_subject)


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
