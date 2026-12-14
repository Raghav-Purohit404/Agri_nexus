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
| ch01 | PASS | 14 | book lint pass; `python -m pytest -q tests/test_book_tools.py`: 6 passed; PDF visual QA 6/14 selected pages; embedded-font check 0 missing | recorded after commit |
| ch02–ch25 | NOT STARTED | NOT MEASURED | NOT RUN | — |

## RESUME_HERE

Current checkpoint: Chapter 1 content is drafted, rendered, linted, and its selected pages visually reviewed. Continue with Chapter 2 after committing the pipeline and Chapter 1 separately. Remaining required work: Chapters 2–25 and appendices from the user's book prompt; complete 38-lab catalog and checker suite; build both volumes; verify page floors; generate final reproducible ledger and reports. Do not claim edition completion until those items are implemented and checked.
