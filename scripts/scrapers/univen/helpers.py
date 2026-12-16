"""Per-university helper logic and subject aliases for UNIVEN."""

UNI_ID = "univen"

SUBJECT_ALIASES: dict[str, str] = {}


def normalize_subject(name: str) -> str:
    """Normalize a UNIVEN subject name using university-specific aliases."""
    cleaned = " ".join(name.strip().split())
    return SUBJECT_ALIASES.get(cleaned.lower(), cleaned)
