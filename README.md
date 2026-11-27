# Library Book Metadata Project — Person 1: MIT Collection

## Purpose

Collects, verifies, and parses course reading lists from 12 MIT OpenCourseWare (OCW) courses into structured bibliographic records with validated ISBN-13 identifiers, full raw HTML preservation, and end-to-end source provenance.

## Folder Structure

```text
LibraryBookMetadataProject/
├── data/
│   ├── course_sources.csv                  # Registry of 12 unique MIT OCW course IDs and URLs
│   ├── MANIFEST.csv                        # Scrape metadata, POSIX paths, SHA-256 hashes, and parsed row counts
│   ├── raw/
│   │   ├── mit_pages/                      # Verbatim cached HTML snapshots (<course_id>.html)
│   │   ├── robots/                         # robots.txt snapshots (<host>.txt) and ROBOTS_LOG.csv
│   │   └── reading_items/
│   │       ├── mit_reading_items_parsed.csv
│   │       └── mit_citation_candidates.csv # Earlier candidate-extraction snapshot (historical artifact)
│   └── final/
│       └── mit_reading_items.csv           # Final Person 1 deliverable CSV (93 rows)
├── reports/
│   ├── mit_manual_review.csv               # Synchronized manual review log for incomplete citations
│   └── archive/                            # Historical pre-fix backups (not part of submission data)
├── scripts/
│   └── check_robots.py                     # Standalone script to inspect host robots.txt responses
├── src/
│   └── mit_collection/
│       ├── scraper.py                      # Ethical MIT OCW scraper and robots.txt snapshot logger
│       ├── parser.py                       # HTML citation parser, CSV exporter, and manifest updater
│       ├── isbn.py                         # ISBN normalization, validation, and ISBN-10 -> ISBN-13 conversion
│       └── inspect_citations.py            # Ad-hoc HTML inspection helper used during parser development
└── tests/
    └── mit_collection/
        ├── test_scraper.py
        ├── test_parser.py
        ├── test_isbn.py
        └── test_final_output.py            # Guard checks on data/final/mit_reading_items.csv
```

## Run Order

Run from the project root using the virtual environment Python (`.\.venv\Scripts\python.exe`):

1. **Scraper** (snapshots `robots.txt`, verifies cached HTML SHA-256 hashes, and downloads any uncached pages):
   ```powershell
   .\.venv\Scripts\python.exe -m src.mit_collection.scraper
   ```
2. **Parser** (parses `data/raw/mit_pages/*.html`, writes `data/raw/reading_items/mit_reading_items_parsed.csv`, writes `data/final/mit_reading_items.csv`, synchronizes `reports/mit_manual_review.csv`, and updates `data/MANIFEST.csv` row counts):
   ```powershell
   .\.venv\Scripts\python.exe -m src.mit_collection.parser
   ```
3. **Tests** (runs unit tests and final CSV guard tests):
   ```powershell
   .\.venv\Scripts\python.exe -m pytest -q
   ```

## Ethical Scraping Rules

- **`robots.txt` check:** Every URL (and every redirect hop) is checked against the host's `robots.txt` before fetching, failing closed on 401/403/5xx errors. Each run also snapshots `robots.txt` per host into `data/raw/robots/<host>.txt` and logs retrieval metadata to `data/raw/robots/ROBOTS_LOG.csv`.
- **Descriptive `User-Agent`:** All HTTP requests send `LibraryBookMetadataProject/1.0 (Educational research; contact: mohamedeissa651@gmail.com)`.
- **Rate limiting:** A shared global timer enforces at least a `1.0`-second pause after each request completes across all hosts (or respects a larger `Crawl-delay` from `robots.txt`).
- **SHA-256-verified cache:** Downloaded raw HTML bytes are saved verbatim to `data/raw/mit_pages/<course_id>.html`. On subsequent runs, cached pages are reused only if their SHA-256 digest and `source_url` match `data/MANIFEST.csv`.

## How to Prove the Data's Origin

Every record in `data/final/mit_reading_items.csv` is traceable back to its original MIT OCW web page:

1. **Source URL:** `source_url` in `data/course_sources.csv` and `data/MANIFEST.csv` (`source_url` / `final_url` / `http_status` / `retrieved_at_utc`).
2. **Raw HTML snapshot:** Exact HTTP response bytes saved at `data/raw/mit_pages/<course_id>.html`.
3. **SHA-256 integrity:** The digest in `data/MANIFEST.csv` (`sha256`) matches the SHA-256 hash of the `.html` file on disk.
4. **Element traceability:** `source_html` (POSIX relative path) and `element_index` pinpoint the HTML element inside `article.content`.
5. **Final row preservation:** `original_citation` preserves the exact citation text from that element alongside the parsed fields (`author`, `title`, `edition_text`, `year`, `isbn_raw`, `isbn13`).

## Warning: Do Not Open or Save CSVs in Excel

**Do NOT open or save the CSV files directly in Microsoft Excel.** Excel automatically converts 13-digit `isbn13` values into scientific notation (e.g., `9.78026E+12`) and strips leading zeros from 10-digit `isbn_raw` values (e.g., `0201000296` → `201000296`), permanently corrupting identifiers if saved. Inspect CSVs in VS Code, a plain-text editor, or via Python `csv`.

## `inspect_citations.py` and `mit_citation_candidates.csv`

- `src/mit_collection/inspect_citations.py`: A small diagnostic script used during development to inspect raw HTML container tags (`p`, `li`, `td`, `tr`) for specific courses (`6.100l-fall-2022`, `18.100a-fall-2012`).
- `data/raw/reading_items/mit_citation_candidates.csv`: An earlier 84-row intermediate candidate export retained for historical reference; it is not used by the current parser or final dataset.

## `reports/archive/`

`reports/archive/` holds historical pre-fix backup snapshots (`MANIFEST_before_row_count_sync.csv`, `mit_reading_items_before_parser_fix.csv`, `mit_reading_items_corrupted_backup.csv`, `mit_reading_items_final_before_author_fix.csv`, `mit_reading_items_parsed_before_author_fix.csv`, and `mit_reading_items_parsed_before_manifest_sync.csv`). These backups are preserved only for audit history and **are not part of the submission data**.
