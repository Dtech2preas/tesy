"""Per-university helper logic and subject aliases for UWC."""

UNI_ID = "uwc"

SUBJECT_ALIASES: dict[str, str] = {}


def normalize_subject(name: str) -> str:
    """Normalize a UWC subject name using university-specific aliases."""
    cleaned = " ".join(name.strip().split())
    return SUBJECT_ALIASES.get(cleaned.lower(), cleaned)
