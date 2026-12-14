# Book build ledger

Last updated: 2026-12-14 Asia/Kolkata

## Publishing pipeline checkpoint

- Renderer: `tools/build_book.py`; 3-page smoke PDF created and rendered.
- Book-tool tests: 6 passed after correcting the smoke font assertion to allow separately embedded KaTeX fonts and Type3 vector glyphs.
- Sample lab 19.1 checker: starter fails, private reference passes, deliberately wrong mutant fails.
- Reference solutions remain in the ignored `docs/book/labs/_reference/` directory.
- Chapter-specific checks and commits are tracked below.

## Chapter ledger

| ID | Status | Pages | Tests / QA | Commit |
|---|---|---:|---|---|
| ch01 | PASS | 14 | book lint pass; `python -m pytest -q tests/test_book_tools.py`: 6 passed; PDF visual QA 6/14 selected pages; embedded-font check 0 missing | `5e4cc1465b8f654a3b178cc56d1c45689b29f522` |
| ch02 | PASS | 12 (volume pages 15–26) | book lint pass; `python -m pytest -q tests/test_book_tools.py`: 6 passed; PDF visual QA 6 pages; embedded-font check 0 missing | `ff8e86cbddce558c9b65ae260b2b8849b8baa316` |
| ch03 | PASS | 10 (volume pages 27–36) | book lint pass; `python -m pytest -q tests/test_book_tools.py`: 7 passed; PDF visual QA 6 pages; embedded-font check 0 missing | `39fcca10f06edc5c3b64c46e261ce4a9d529f75b` |
| ch04 | PASS | 10 (volume pages 37–46) | book lint pass; `python -m pytest -q tests/test_book_tools.py`: 7 passed; PDF visual QA 6 pages; embedded-font check 0 missing | `09686add2166dc3e32286a4091fc8ff09c38109f` |
| ch05 | PASS | 10 (volume pages 47–56) | book lint pass; `python -m pytest -q tests/test_book_tools.py`: 7 passed; PDF visual QA 6 pages; embedded-font check 0 missing | `39fcca10f06edc5c3b64c46e261ce4a9d529f75b` |
| ch06–ch25 | NOT STARTED | NOT MEASURED | NOT RUN | — |

## RESUME_HERE

Last verified update: 2026-12-14 Asia/Kolkata. Current checkpoint: Chapters 1–3 are drafted, rendered, linted, and selected pages visually reviewed. Volume 1 currently has 36 pages; Chapter 3 spans pages 27–36. Continue with Chapter 4. Remaining required work: Chapters 3–25 and appendices from the user's book prompt; complete 38-lab catalog and checker suite; build both volumes; verify page floors; generate final reproducible ledger and reports. Do not claim edition completion until those items are implemented and checked.
