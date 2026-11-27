
import re


def normalize_isbn(isbn: str) -> str:
    """Remove spaces and hyphens from an ISBN."""
    if not isinstance(isbn, str):
        return ""

    return re.sub(r"[\s\-\u2010-\u2015\u2212]", "", isbn).upper()


def is_valid_isbn10(isbn: str) -> bool:
    """Validate an ISBN-10 using its modulo-11 check digit."""
    value = normalize_isbn(isbn)

    if not re.fullmatch(r"[0-9]{9}[0-9X]", value, re.ASCII):
        return False

    digits = [int(char) if char != "X" else 10 for char in value]

    checksum = sum(
        digit * weight
        for digit, weight in zip(digits, range(10, 0, -1))
    )

    return checksum % 11 == 0


def is_valid_isbn13(isbn: str) -> bool:
    """Validate an ISBN-13 (978/979 prefix) using alternating weights of 1 and 3."""
    value = normalize_isbn(isbn)

    if not re.fullmatch(r"97[89][0-9]{10}", value, re.ASCII):
        return False

    digits = [int(char) for char in value]

    checksum = sum(
        digit * (1 if index % 2 == 0 else 3)
        for index, digit in enumerate(digits)
    )

    return checksum % 10 == 0


def isbn10_to_isbn13(isbn: str) -> str:
    """Convert a valid ISBN-10 into ISBN-13. Return empty if invalid."""
    value = normalize_isbn(isbn)

    if not is_valid_isbn10(value):
        return ""

    first_twelve = "978" + value[:9]
    digits = [int(char) for char in first_twelve]

    checksum = sum(
        digit * (1 if index % 2 == 0 else 3)
        for index, digit in enumerate(digits)
    )

    check_digit = (10 - checksum % 10) % 10

    return first_twelve + str(check_digit)


def to_isbn13(isbn: str) -> str:
    """Validate an ISBN and return its ISBN-13 representation."""
    value = normalize_isbn(isbn)

    if is_valid_isbn13(value):
        return value

    if is_valid_isbn10(value):
        return isbn10_to_isbn13(value)

    return ""
