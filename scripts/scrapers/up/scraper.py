#!/usr/bin/env python3
"""Scraper for UP (up) course and admission requirements."""

import re
import sys
from pathlib import Path

import requests
from bs4 import BeautifulSoup

ROOT_DIR = Path(__file__).resolve().parents[3]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.scrapers.common.helpers import (
    NON_ACADEMIC_KEYWORDS,
    extract_level_and_percentage,
    save_uni_data,
)
from scripts.scrapers.up.helpers import UNI_ID, normalize_subject

URL = "https://universityqualifications.co.za/universities/university-of-pretoria/programmes"


def _parse_single_subject(part: str) -> list[dict]:
    """Parse a single subject clause into a list of requirement dicts."""
    part = part.strip()
    if not part:
        return []
    if "APS" in part and "with Mathematics" not in part:
        return []
    if "Qualification Code" in part:
        return []
    if "not accepted" in part.lower() or "not applicable" in part.lower():
        return []

    results = []
    if ":" in part:
        subject_raw, req_text = part.split(":", 1)
        subject_raw = subject_raw.strip()
        if "APS" in subject_raw or "Qualification Code" in subject_raw:
            return []

        lvl, pct = extract_level_and_percentage(req_text)
        if lvl or pct:
            for s in subject_raw.split("/"):
                s_clean = normalize_subject(s)
                if not s_clean:
                    continue
                req = {"subject": s_clean}
                if lvl:
                    req["level"] = lvl
                if pct:
                    req["percentage"] = pct
                results.append(req)
    else:
        match = re.search(r"([A-Za-z\s/]+)\s+(\d)\s*\((\d+)%\+?\)", part)
        if match:
            subj = match.group(1).strip()
            for s in subj.split("/"):
                s_clean = normalize_subject(s)
                if s_clean and "APS" not in s_clean and "Qualification Code" not in s_clean:
                    results.append({
                        "subject": s_clean,
                        "level": match.group(2),
                        "percentage": match.group(3),
                    })
    return results


def parse_subjects(text: str) -> list:
    """Parse academic requirement text into AND/OR structured requirements."""
    required_subjects = []
    for clause in re.split(r"[,;]", text):
        clause = clause.strip()
        if not clause:
            continue

        or_parts = re.split(r"(?i)(?<=\))\s+OR\s+|\s+OR\s+", clause)
        or_group = []
        for part in or_parts:
            or_group.extend(_parse_single_subject(part))

        if len(or_group) == 1:
            required_subjects.append(or_group[0])
        elif len(or_group) > 1:
            required_subjects.append(or_group)

    return required_subjects


def scrape() -> dict:
    """Scrape UP prospectus data and return the faculty-grouped course dict."""
    response = requests.get(URL, timeout=20)
    response.raise_for_status()
    soup = BeautifulSoup(response.content, "html.parser")

    programs_by_faculty: dict[str, list] = {}

    for article in soup.find_all("article", class_="card"):
        badges = article.find_all("span", class_="badge")

        faculty = ""
        duration = ""
        aps = ""
        for badge in badges:
            text = badge.text.strip()
            if not faculty and (
                text.startswith("Faculty") or "bg-soft-primary" in badge.get("class", [])
            ):
                faculty = text
            elif "year" in text.lower():
                m = re.search(r"(\d+)", text)
                if m:
                    duration = m.group(1)
            elif "APS:" in text:
                m = re.search(r"APS:\s*(\d+)", text)
                if m:
                    aps = m.group(1)

        if not faculty:
            faculty = "Unknown Faculty"

        course_name_el = article.find("h3")
        course_name = course_name_el.text.strip() if course_name_el else "Unknown Course"

        key_reqs = ""
        add_reqs = ""
        for p_title in article.find_all("p", class_="text-uppercase"):
            title_text = p_title.text.strip().lower()
            req_p = p_title.find_next_sibling("p")
            if not req_p:
                details = p_title.find_next_sibling("details")
                if details:
                    req_p = details.find("p")
            if not req_p:
                continue

            if "key requirements" in title_text:
                key_reqs = req_p.text.strip()
            elif "additional requirements" in title_text:
                add_reqs = req_p.text.strip()

        raw_requirements = f"{key_reqs} {add_reqs}".strip()
        required_subjects = []
        non_academic_requirements = []

        for sentence in re.split(r"[.!?]", raw_requirements):
            sentence = sentence.strip()
            if not sentence:
                continue
            if any(kw.lower() in sentence.lower() for kw in NON_ACADEMIC_KEYWORDS):
                non_academic_requirements.append(sentence)
            else:
                required_subjects.extend(parse_subjects(sentence))

        programs_by_faculty.setdefault(faculty, []).append({
            "course_name": course_name,
            "course_code": "",
            "duration": duration,
            "aps": aps,
            "required_subjects": required_subjects,
            "nonAcademicRequirements": non_academic_requirements,
            "rawRequirements": raw_requirements,
        })

    return programs_by_faculty


if __name__ == "__main__":
    data = scrape()
    out_path = save_uni_data(UNI_ID, data)
    print(f"Saved {UNI_ID} data to {out_path}")
