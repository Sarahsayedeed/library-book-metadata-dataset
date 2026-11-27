from src.mit_collection.isbn import (
    normalize_isbn,
    is_valid_isbn10,
    is_valid_isbn13,
    isbn10_to_isbn13,
    to_isbn13,
)


def test_normalize_isbn():
    assert normalize_isbn("0-306-40615-2") == "0306406152"
    assert normalize_isbn("978 0 306 40615 7") == "9780306406157"
    assert normalize_isbn("0\u2013306\u201340615\u20132") == "0306406152"


def test_normalize_isbn_edge_cases():
    assert normalize_isbn("") == ""
    assert normalize_isbn("   ") == ""
    assert normalize_isbn(None) == ""
    assert normalize_isbn(9780306406157) == ""


def test_valid_isbn10():
    assert is_valid_isbn10("0306406152")
    assert is_valid_isbn10("0-8044-2957-X")
    assert is_valid_isbn10("0-8044-2957-x")


def test_invalid_isbn10():
    assert not is_valid_isbn10("0306406153")
    assert not is_valid_isbn10("12345")
    assert not is_valid_isbn10("X306406152")
    assert not is_valid_isbn10("")
    assert not is_valid_isbn10(None)
    assert not is_valid_isbn10("０３０６４０６１５２")


def test_valid_isbn13():
    assert is_valid_isbn13("9780306406157")
    assert is_valid_isbn13("978-0-306-40615-7")
    assert is_valid_isbn13("9791032300008")


def test_invalid_isbn13():
    assert not is_valid_isbn13("9780306406158")
    assert not is_valid_isbn13("12345")
    assert not is_valid_isbn13("0000000000000")
    assert not is_valid_isbn13("")
    assert not is_valid_isbn13(None)
    assert not is_valid_isbn13("９７８０３０６４０６１５７")
    assert to_isbn13("９７８０３０６４０６１５７") == ""


def test_isbn10_to_isbn13():
    assert isbn10_to_isbn13("0306406152") == "9780306406157"
    assert isbn10_to_isbn13("0201000296") == "9780201000290"


def test_isbn10_with_x_to_isbn13():
    assert isbn10_to_isbn13("0-8044-2957-X") == "9780804429573"
    assert isbn10_to_isbn13("0-8044-2957-x") == "9780804429573"


def test_to_isbn13():
    assert to_isbn13("0306406152") == "9780306406157"
    assert to_isbn13("9780306406157") == "9780306406157"
    assert to_isbn13("978-0-306-40615-7") == "9780306406157"
    assert to_isbn13("invalid") == ""
    assert to_isbn13(None) == ""


def test_invalid_isbn10_conversion():
    assert isbn10_to_isbn13("0306406153") == ""
