import csv
from bs4 import BeautifulSoup

from src.mit_collection import parser


COURSE = {
    "course_id": "test-course",
    "course_title": "Test Course",
    "source_url": "https://ocw.mit.edu/test-course",
}


def test_extract_isbns():
    result = parser.extract_isbns("ISBN: 9780262033848")
    assert result == "9780262033848"


def test_extract_year():
    result = parser.extract_year(
        "Originally published 2001, revised 2009. "
        "ISBN: 9780262033848"
    )
    assert result == "2009"


def test_extract_edition():
    assert parser.extract_edition("Introduction to Algorithms, 3rd ed.") == "3rd ed"
    assert parser.extract_edition("Python, Third Edition, MIT Press") == "Third Edition"


def test_extract_author_removes_leading_lecture_annotations():
    result = parser.extract_author("[* Lectures 14, 16-20] Cover, Thomas")
    assert result == "Cover, Thomas"


def test_clean_citation_removes_purchase_link_and_empty_brackets():
    html = """
    <p>
        John Guttag’s <em>Introduction to Python</em>, MIT Press.
        [ <a href="#">Buy at MIT Press</a> ]
    </p>
    """
    element = BeautifulSoup(html, "html.parser").p
    cleaned = parser.clean_citation_text(element)

    assert "Buy at MIT Press" not in cleaned
    assert "[ ]" not in cleaned
    assert "Introduction to Python" in cleaned
    assert element.find("a") is not None


def test_parse_book_citation_strips_trailing_period_from_title():
    html = """
    <p>
        Thomas H. Cormen,
        Charles E. Leiserson,
        Ronald L. Rivest, and Clifford Stein,
        <em>Introduction to Algorithms.</em>,
        3rd ed., 2009.
        ISBN: 9780262033848
    </p>
    """
    element = BeautifulSoup(html, "html.parser").p
    record = parser.parse_element(element, COURSE, 1)

    assert record is not None
    assert record["title"] == "Introduction to Algorithms"
    assert record["year"] == "2009"
    assert record["edition_text"] == "3rd ed"
    assert record["isbn13"] == "9780262033848"
    assert record["item_type"] == "book"
    assert record["review_status"] == "auto_parsed"
    assert record["source_html"] == "data/raw/mit_pages/test-course.html"


def test_multivolume_book_with_vol_is_not_misclassified_as_article():
    html = """
    <p>
        Bach, E., and J. Shallit. <em>Algorithmic Number Theory</em>.
        Vol. 1. Cambridge, MA: MIT Press, 1996. ISBN: 9780262024051.
    </p>
    """
    element = BeautifulSoup(html, "html.parser").p
    record = parser.parse_element(element, COURSE, 1)

    assert record is not None
    assert record["item_type"] == "book"
    assert record["isbn13"] == "9780262024051"


def test_book_without_isbn_needs_review():
    html = """
    <p>
        Thomas H. Cormen,
        <em>Introduction to Algorithms</em>,
        3rd ed., 2009.
    </p>
    """
    element = BeautifulSoup(html, "html.parser").p
    record = parser.parse_element(element, COURSE, 1)

    assert record is not None
    assert record["review_status"] == "needs_review"
    assert "missing_isbn" in record["review_notes"]


def test_book_with_invalid_isbn_needs_review():
    html = """
    <p>
        Thomas H. Cormen,
        <em>Introduction to Algorithms</em>,
        3rd ed., 2009.
        ISBN: 9780262033849
    </p>
    """
    element = BeautifulSoup(html, "html.parser").p
    record = parser.parse_element(element, COURSE, 1)

    assert record is not None
    assert record["isbn13"] == ""
    assert record["review_status"] == "needs_review"
    assert "invalid_isbn" in record["review_notes"]


def test_extract_course_records_resolves_ditto_author_and_table_cells(tmp_path, monkeypatch):
    html = """
    <html>
        <article class="content">
            <p>
                Bentley, Jon Louis. <em>Programming Pearls</em>.
                Addison-Wesley, 1986. ISBN: 0201103311.
            </p>
            <p>
                ———. <em>More Programming Pearls</em>.
                Addison-Wesley, 1988. ISBN: 0201118890.
            </p>
            <table>
                <tr>
                    <td>Network flows</td>
                    <td>
                        Ahuja, R. K., T. L. Magnanti, and J. B. Orlin.
                        <em>Network Flows</em>. Prentice Hall, 1993.
                        ISBN: 9780136175490.
                    </td>
                </tr>
            </table>
        </article>
    </html>
    """
    monkeypatch.setattr(parser, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(parser, "RAW_PAGES_DIR", tmp_path)

    page = tmp_path / "test-course.html"
    page.write_text(html, encoding="utf-8")

    records = parser.extract_course_records(COURSE)

    assert len(records) == 3
    assert records[1]["author"] == "Bentley, Jon Louis"
    assert records[1]["review_status"] == "auto_parsed"
    assert records[1]["isbn13"] == "9780201118896"
    assert records[2]["title"] == "Network Flows"
    assert records[2]["isbn13"] == "9780136175490"


def test_extract_course_records_flags_unresolved_leading_ditto_author(tmp_path, monkeypatch):
    html = """
    <html>
        <article class="content">
            <p>
                ———. <em>Orphan Ditto Book</em>. 1990. ISBN: 9780262033848.
            </p>
        </article>
    </html>
    """
    monkeypatch.setattr(parser, "RAW_PAGES_DIR", tmp_path)
    (tmp_path / "test-course.html").write_text(html, encoding="utf-8")

    records = parser.extract_course_records(COURSE)

    assert len(records) == 1
    assert records[0]["author"] == ""
    assert records[0]["review_status"] == "needs_review"
    assert "missing_author" in records[0]["review_notes"]


def test_extract_course_records_deduplicates_citations(tmp_path, monkeypatch):
    html = """
    <html>
        <article class="content">
            <p>
                Thomas H. Cormen,
                <em>Introduction to Algorithms</em>,
                3rd ed., 2009.
                ISBN: 9780262033848
            </p>
            <p>
                Thomas H. Cormen,
                <em>Introduction to Algorithms</em>,
                3rd ed., 2009.
                ISBN: 9780262033848
            </p>
        </article>
    </html>
    """
    monkeypatch.setattr(parser, "PROJECT_ROOT", tmp_path)
    monkeypatch.setattr(parser, "RAW_PAGES_DIR", tmp_path)

    page = tmp_path / "test-course.html"
    page.write_text(html, encoding="utf-8")

    records = parser.extract_course_records(COURSE)

    assert len(records) == 1
    assert records[0]["title"] == "Introduction to Algorithms"
    assert records[0]["isbn13"] == "9780262033848"


def test_extract_course_records_handles_missing_page(tmp_path, monkeypatch):
    monkeypatch.setattr(parser, "RAW_PAGES_DIR", tmp_path)
    assert parser.extract_course_records(COURSE) == []


def test_extract_course_records_handles_missing_article(tmp_path, monkeypatch):
    monkeypatch.setattr(parser, "RAW_PAGES_DIR", tmp_path)
    (tmp_path / "test-course.html").write_text(
        "<html><body><p>No course article here.</p></body></html>",
        encoding="utf-8",
    )
    assert parser.extract_course_records(COURSE) == []


def test_save_records_preserves_required_columns_and_citation(tmp_path, monkeypatch):
    html = """
    <p>
        Thomas H. Cormen,
        <em>Introduction to Algorithms</em>,
        3rd ed., 2009.
        ISBN: 9780262033848
    </p>
    """
    element = BeautifulSoup(html, "html.parser").p
    record = parser.parse_element(element, COURSE, 1)

    output_file = tmp_path / "test_output.csv"
    monkeypatch.setattr(parser, "OUTPUT_FILE", output_file)

    parser.save_records([record])

    with output_file.open("r", encoding="utf-8-sig", newline="") as file:
        saved_records = list(csv.DictReader(file))

    assert len(saved_records) == 1
    assert saved_records[0]["isbn13"] == "9780262033848"
    assert saved_records[0]["original_citation"] == record["original_citation"]


def test_sync_manual_review_report_preserves_notes(tmp_path):
    report_path = tmp_path / "mit_manual_review.csv"
    report_path.write_text(
        "course_id,title,missing_fields,source_evidence,review_decision\n"
        "test-course,Sample Book.,year,Manual evidence,Keep year empty.\n",
        encoding="utf-8",
    )

    records = [
        {
            "course_id": "test-course",
            "title": "Sample Book",
            "review_status": "needs_review",
            "review_notes": "missing_year",
        },
        {
            "course_id": "test-course",
            "title": "Complete Book",
            "review_status": "auto_parsed",
            "review_notes": "",
        },
    ]

    rows = parser.sync_manual_review_report(records, report_path=report_path)

    assert len(rows) == 1
    assert rows[0]["title"] == "Sample Book"
    assert rows[0]["source_evidence"] == "Manual evidence"
    assert rows[0]["review_decision"] == "Keep year empty."


def test_update_manifest_row_counts(tmp_path, monkeypatch):
    manifest_file = tmp_path / "MANIFEST.csv"

    with manifest_file.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["course_id", "course_title", "row_count", "sha256"],
        )
        writer.writeheader()
        writer.writerows([
            {"course_id": "course-a", "course_title": "Course A", "row_count": "0", "sha256": "hash-a"},
            {"course_id": "course-b", "course_title": "Course B", "row_count": "0", "sha256": "hash-b"},
            {"course_id": "course-c", "course_title": "Course C", "row_count": "99", "sha256": "hash-c"},
        ])

    monkeypatch.setattr(parser, "MANIFEST_PATH", manifest_file)

    records = [
        {"course_id": "course-a"},
        {"course_id": "course-a"},
        {"course_id": "course-b"},
    ]

    assert parser.update_manifest_row_counts(records) is True

    with manifest_file.open("r", encoding="utf-8-sig", newline="") as file:
        updated_rows = {row["course_id"]: row for row in csv.DictReader(file)}

    assert updated_rows["course-a"]["row_count"] == "2"
    assert updated_rows["course-b"]["row_count"] == "1"
    assert updated_rows["course-c"]["row_count"] == "0"
    assert updated_rows["course-a"]["course_title"] == "Course A"
    assert updated_rows["course-a"]["sha256"] == "hash-a"


def test_update_manifest_row_counts_handles_missing_manifest(tmp_path, monkeypatch):
    manifest_file = tmp_path / "missing_manifest.csv"
    monkeypatch.setattr(parser, "MANIFEST_PATH", manifest_file)

    assert parser.update_manifest_row_counts([]) is False
    assert not manifest_file.exists()
