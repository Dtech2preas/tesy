"""Per-university helper logic and subject aliases for UFS."""

UNI_ID = "ufs"

SUBJECT_ALIASES: dict[str, str] = {}


def normalize_subject(name: str) -> str:
    """Normalize a UFS subject name using university-specific aliases."""
    cleaned = " ".join(name.strip().split())
    return SUBJECT_ALIASES.get(cleaned.lower(), cleaned)
