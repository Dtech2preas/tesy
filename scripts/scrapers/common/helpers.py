"""Common parsing, normalization, and I/O helpers for university scrapers."""

import json
import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[3]
UNIVERSITIES_DIR = ROOT_DIR / "universities"

LEVEL_TO_MIN_PERCENT = {
    "1": "0",
    "2": "30",
    "3": "40",
    "4": "50",
    "5": "60",
    "6": "70",
    "7": "80",
}

NON_ACADEMIC_KEYWORDS = [
    "interview",
    "portfolio",
    "audition",
    "medical examination",
    "medical certificate",
    "selection process",
    "selection test",
    "questionnaire",
    "fitness assessment",
    "phobias evaluation",
    "letter of recommendation",
    "motivational letter",
    "police clearance",
    "registration requirements",
    "required documentation",
    "work experience",
    "working experience",
    "practical assessments",
    "proof of employment",
    "committee",
    "write an essay",
    "official letter",
    "late applications",
]


def get_uni_data_path(uni_id: str) -> Path:
    return UNIVERSITIES_DIR / uni_id / "data.json"


def load_uni_data(uni_id: str) -> dict:
    with open(get_uni_data_path(uni_id), "r", encoding="utf-8") as f:
        return json.load(f)


def save_uni_data(uni_id: str, data: dict) -> Path:
    path = get_uni_data_path(uni_id)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    return path


def extract_level_and_percentage(text: str) -> tuple[str, str]:
    """Extract (nsc_level, min_percentage) strings from requirement text."""
    if not text:
        return "", ""

    # e.g. "5 (60%+)" or "Level 5 (60%)"
    m = re.search(r"(\d)\s*\(\s*(\d{2,3})\s*%?\+?\s*\)", text)
    if m:
        return m.group(1), m.group(2)

    # e.g. "60-69%" or "60%"
    m = re.search(r"(\d{2,3})\s*(?:-\s*\d{2,3})?\s*%", text)
    if m:
        pct = m.group(1)
        lvl = percent_to_level(int(pct))
        return lvl, pct

    # e.g. "Level 5" or "Code 4"
    m = re.search(r"(?:level|code)\s*([1-7])\b", text, re.IGNORECASE)
    if m:
        lvl = m.group(1)
        return lvl, LEVEL_TO_MIN_PERCENT.get(lvl, "")

    # Standalone single digit 1-7
    m = re.search(r"\b([1-7])\b", text)
    if m:
        lvl = m.group(1)
        return lvl, LEVEL_TO_MIN_PERCENT.get(lvl, "")

    return "", ""


def percent_to_level(pct: int) -> str:
    if pct >= 80:
        return "7"
    if pct >= 70:
        return "6"
    if pct >= 60:
        return "5"
    if pct >= 50:
        return "4"
    if pct >= 40:
        return "3"
    if pct >= 30:
        return "2"
    return "1"


def is_non_academic(sentence: str) -> bool:
    s = sentence.lower()
    return any(kw in s for kw in NON_ACADEMIC_KEYWORDS)


def split_non_academic(raw_text: str) -> tuple[list[str], list[str]]:
    """Split raw requirement text into (academic_sentences, non_academic_sentences)."""
    academic = []
    non_academic = []
    for sentence in re.split(r"[.!?;\n]+", raw_text or ""):
        sentence = sentence.strip()
        if not sentence:
            continue
        if is_non_academic(sentence):
            non_academic.append(sentence)
        else:
            academic.append(sentence)
    return academic, non_academic
