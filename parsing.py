"""Pure-stdlib helpers for extracting candidate data.

Keeping these functions free of Torch/python-docx imports makes them easy to
unit test and keeps the CI job fast.
"""

import re
from typing import Dict, Tuple

EMAIL_PATTERN = re.compile(
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"
)

PHONE_PATTERNS = [
    re.compile(r"\+49[-\s]?\d{3}[-\s]?\d{3}[-\s]?\d{4,5}"),
    re.compile(r"0\d{3}[-\s]?\d{3}[-\s]?\d{4,5}"),
    re.compile(r"\+49[-\s]?\d{10,11}"),
    re.compile(r"0\d{9,11}"),
]

_NAME_STOPWORDS = {
    "lebenslauf", "curriculum", "vitae", "resume", "cv", "profil",
    "profile", "anschreiben", "bewerbung", "bewerberprofil",
}


def extract_contact_info(text: str) -> Dict[str, str]:
    """Extract email and phone from free text. Name extraction is handled by NER."""
    contact_info = {"email": "", "phone": "", "name": ""}

    email_match = EMAIL_PATTERN.search(text)
    if email_match:
        contact_info["email"] = email_match.group(0)

    for pattern in PHONE_PATTERNS:
        phone_match = pattern.search(text)
        if phone_match:
            contact_info["phone"] = phone_match.group(0)
            break

    return contact_info


def split_name(full_name: str) -> Tuple[str, str]:
    """Split a full name into (first names, last name)."""
    parts = [part for part in full_name.split() if part]
    if not parts:
        return "", ""
    if len(parts) == 1:
        return parts[0], ""
    return " ".join(parts[:-1]), parts[-1]


def guess_name(text: str) -> str:
    """Best-effort name heuristic used when NER does not find a person.

    Looks at the first few lines for 2-4 capitalised words that do not contain
    digits, an email address, or a document heading such as "Lebenslauf".
    """
    for line in text.splitlines()[:10]:
        candidate = " ".join(line.split())
        words = candidate.split()

        if not 2 <= len(words) <= 4:
            continue
        if any(word.lower().strip(".,:") in _NAME_STOPWORDS for word in words):
            continue
        if any(any(char.isdigit() for char in word) or "@" in word for word in words):
            continue
        if all(word[0].isupper() for word in words if word):
            return candidate

    return ""
