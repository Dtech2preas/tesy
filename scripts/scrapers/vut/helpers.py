"""Per-university helper logic and subject aliases for VUT."""

UNI_ID = "vut"

SUBJECT_ALIASES: dict[str, str] = {}


def normalize_subject(name: str) -> str:
    """Normalize a VUT subject name using university-specific aliases."""
    cleaned = " ".join(name.strip().split())
    return SUBJECT_ALIASES.get(cleaned.lower(), cleaned)
