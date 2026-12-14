# Book build ledger

Last updated: 2026-12-14 11:29 Asia/Kolkata

## Publishing pipeline checkpoint

- `tools/build_book.py` created the required 3-page smoke PDF. The sample visual QA rendered its pages and verified embedded fonts.
- Book-tool tests passed after adding chapter-numbered equation tags. Latest run: 7 passed.
- Sample lab 19.1 checker produced the required outcomes: starter fails, private reference passes, wrong mutant fails. Its files are still untracked draft material; reference implementations are ignored under `docs/book/labs/_reference/`.
- Book code listings are extracted from repository files at build time and include source hashes. HALO signatures are AST-extracted; no HALO internals were implemented.

## Chapter ledger

| ID | Status | Pages | Tests / QA | Commit |
|---|---|---:|---|---|
| ch01 | PASS | 11 (volume pages 4–14; pages 1–3 are front matter) | book lint pass; book-tool tests 6 passed; visual QA 6 pages; 0 missing embedded fonts | `5e4cc1465b8f654a3b178cc56d1c45689b29f522` |
| ch02 | PASS | 12 (volume pages 15–26) | book lint pass; book-tool tests 6 passed; visual QA 6 pages; 0 missing embedded fonts | `ff8e86cbddce558c9b65ae260b2b8849b8baa316` |
| ch03 | PASS | 10 (volume pages 27–36) | book lint pass; book-tool tests 7 passed; visual QA 6 pages; 0 missing embedded fonts | `12bf175c0bdad17cb4833d128b14b64cb6c7e36b` |
| ch04 | PASS | 10 (volume pages 37–46) | book lint pass; book-tool tests 7 passed; visual QA 6 pages; 0 missing embedded fonts | `09686add2166dc3e32286a4091fc8ff09c38109f` |
| ch05 | PASS | 10 (volume pages 47–56) | book lint pass; book-tool tests 7 passed; visual QA 6 pages; 0 missing embedded fonts | `39fcca10f06edc5c3b64c46e261ce4a9d529f75b` |
| ch06 | PASS | 11 (volume pages 57–67) | chapter lint pass; book-tool tests 7 passed; both labs: starter fail/reference pass/mutant caught; visual QA 6 pages; 0 missing embedded fonts | pending this commit |
| ch07 | PASS | 10 (volume pages 68–77) | lint passed; book-tool tests 7 passed; lab 7.1 starter fail/reference pass/mutant caught; visual QA 6 pages; 0 missing embedded fonts | `44da9db7879e3616feea3c740f9a782262926a0e` |
| ch08 | PASS | 10 (volume pages 78–87) | lint passed; book-tool tests 7 passed; both labs starter fail/reference pass/mutant caught; visual QA 6 pages; 0 missing embedded fonts | pending this commit |
| ch09–ch25 | NOT STARTED | NOT MEASURED | NOT RUN | — |

## RESUME_HERE

2026-12-14 11:29 Asia/Kolkata. Chapters 1–5 are drafted, rendered, linted, and visually reviewed. Volume 1 currently has 56 pages; Chapter 5 spans volume pages 47–56. Resume with Chapter 6 (uncertainty; two required labs), following the user's pasted textbook prompt and this ledger. Latest chapter commit is `39fcca10f06edc5c3b64c46e261ce4a9d529f75b`; subsequent ledger checkpoint commit is `b1cdee6e69ad03ab92fc68bee923f19369b5f078`. Latest test evidence: `python -m pytest -q tests/test_book_tools.py` = 7 passed; Chapter 5 lint passed; 6 selected PDF pages were rendered and reviewed with 0 missing embedded fonts. Remaining: Chapters 6–25, required appendices, 37 labs (only uncommitted sample lab 19.1 exists), full final-volume builds, 180/150 page-floor verification, commit-history appendix, and final reports. Do not claim full-book completion until each required artifact is committed and verified.
