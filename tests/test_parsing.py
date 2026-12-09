import pytest

from parsing import extract_contact_info, guess_name, split_name


def test_extract_email_and_german_phone():
    text = "Max Mustermann\nE-Mail: max@example.com\nTel: +49 170 1234567"

    info = extract_contact_info(text)

    assert info["email"] == "max@example.com"
    assert info["phone"] == "+49 170 1234567"


def test_extract_contact_info_returns_empty_strings_when_missing():
    info = extract_contact_info("Keine Kontaktdaten vorhanden")

    assert info == {"email": "", "phone": "", "name": ""}


@pytest.mark.parametrize(
    ("full_name", "expected"),
    [
        ("Max Mustermann", ("Max", "Mustermann")),
        ("Max Peter Mustermann", ("Max Peter", "Mustermann")),
        ("Max", ("Max", "")),
        ("", ("", "")),
    ],
)
def test_split_name(full_name, expected):
    assert split_name(full_name) == expected


def test_guess_name_skips_document_headings():
    text = "Lebenslauf\nMax Mustermann\nE-Mail: max@example.com"

    assert guess_name(text) == "Max Mustermann"


def test_guess_name_returns_empty_when_no_candidate():
    text = "Curriculum Vitae\n2020 - 2024\nBerufserfahrung"

    assert guess_name(text) == ""
