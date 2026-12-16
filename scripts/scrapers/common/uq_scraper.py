"""Shared scraper for universityqualifications.co.za programme pages."""

import re
from typing import Callable

import requests
from bs4 import BeautifulSoup

from scripts.scrapers.common.helpers import (
    NON_ACADEMIC_KEYWORDS,
    extract_level_and_percentage,
)


def _clean_subject_name(name: str, normalize_fn: Callable[[str], str]) -> str:
    """Strip parenthetical notes like (TVET N4) and normalize."""
    cleaned = re.sub(r"\([^)]*\)", "", name).strip()
    return normalize_fn(cleaned)


def _parse_single_subject(part: str, normalize_fn: Callable[[str], str]) -> tuple[list[dict], bool]:
    """Parse a single subject clause. Returns (list_of_dicts, has_explicit_score)."""
    part = part.strip()
    if not part:
        return [], False
    if "APS" in part and "with Mathematics" not in part:
        return [], False
    if "Qualification Code" in part:
        return [], False
    if "not accepted" in part.lower() or "not applicable" in part.lower():
        return [], False

    results = []
    if ":" in part:
        subject_raw, req_text = part.split(":", 1)
        subject_raw = subject_raw.strip()
        if "APS" in subject_raw or "Qualification Code" in subject_raw:
            return [], False

        lvl, pct = extract_level_and_percentage(req_text)
        if lvl or pct:
            for s in subject_raw.split("/"):
                s_clean = _clean_subject_name(s, normalize_fn)
                if not s_clean:
                    continue
                req = {"subject": s_clean}
                if lvl:
                    req["level"] = lvl
                if pct:
                    req["percentage"] = pct
                results.append(req)
            return results, True
        return [], False

    # No colon: e.g. "English 4 (50-59%)" or "Mathematics 60% (50-59%)"
    m = re.search(r"(\d\s*\(\d+(?:-\d+)?%\+?\)|\d+%\s*\(\d+(?:-\d+)?%\)|\d+\s*%)\s*$", part)
    if m:
        subj_raw = part[: m.start()].strip()
        lvl, pct = extract_level_and_percentage(m.group(1))
        if subj_raw and (lvl or pct):
            for s in subj_raw.split("/"):
                s_clean = _clean_subject_name(s, normalize_fn)
                if s_clean and "APS" not in s_clean and "Qualification Code" not in s_clean:
                    req = {"subject": s_clean}
                    if lvl:
                        req["level"] = lvl
                    if pct:
                        req["percentage"] = pct
                    results.append(req)
            return results, True

    # Bare subject name without score (may inherit score from next OR part)
    if not re.search(r"\d", part):
        for s in part.split("/"):
            s_clean = _clean_subject_name(s, normalize_fn)
            if s_clean and "APS" not in s_clean and "Qualification Code" not in s_clean:
                results.append({"subject": s_clean})
        return results, False

    return [], False


def parse_subjects(text: str, normalize_fn: Callable[[str], str] | None = None) -> list:
    """Parse academic requirement text into AND/OR structured requirements."""
    norm = normalize_fn or (lambda s: " ".join(s.strip().split()))
    text = re.sub(
        r"(?i)^(?:compulsory subjects achievement level|compulsory subjects|subject requirements|minimum requirements)\s*:\s*",
        "",
        text.strip(),
    )

    required_subjects = []
    for clause in re.split(r"[,;]", text):
        clause = clause.strip()
        if not clause:
            continue

        or_parts = re.split(r"(?i)\s+OR\s+", clause)
        parsed_parts = [_parse_single_subject(p, norm) for p in or_parts]

        # Inherit level/percentage from the next OR part that has one
        last_lvl, last_pct = "", ""
        for items, has_score in reversed(parsed_parts):
            if has_score and items:
                last_lvl = items[0].get("level", "")
                last_pct = items[0].get("percentage", "")
            elif not has_score and (last_lvl or last_pct):
                for item in items:
                    if last_lvl:
                        item["level"] = last_lvl
                    if last_pct:
                        item["percentage"] = last_pct

        or_group = [item for items, has_score in parsed_parts for item in items if item.get("level") or item.get("percentage")]

        if len(or_group) == 1:
            required_subjects.append(or_group[0])
        elif len(or_group) > 1:
            required_subjects.append(or_group)

    return required_subjects


def _is_math_entry(entry) -> bool:
    items = entry if isinstance(entry, list) else [entry]
    return any("math" in item.get("subject", "").lower() for item in items)


def _merge_adjacent_math(reqs: list) -> list:
    """Merge adjacent Math / Maths Lit entries into a single OR group."""
    merged = []
    for item in reqs:
        if merged and _is_math_entry(merged[-1]) and _is_math_entry(item):
            prev = merged[-1] if isinstance(merged[-1], list) else [merged[-1]]
            curr = item if isinstance(item, list) else [item]
            merged[-1] = prev + curr
        else:
            merged.append(item)
    return merged


def scrape_uq_programmes(
    url: str,
    normalize_fn: Callable[[str], str] | None = None,
    timeout: int = 20,
) -> dict:
    """Scrape a universityqualifications.co.za programmes page into faculty-grouped courses."""
    response = requests.get(url, timeout=timeout)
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
                required_subjects.extend(parse_subjects(sentence, normalize_fn))

        required_subjects = _merge_adjacent_math(required_subjects)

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
