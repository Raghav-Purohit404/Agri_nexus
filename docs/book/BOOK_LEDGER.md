# Book implementation ledger

Last updated: 2026-12-14 13:33 Asia/Kolkata

## Publishing and evidence rules

- Publishing scripts, source-hashed code snippets, equation numbering, bundled local math/font assets, and sample PDF smoke QA are implemented.
- Book-tool test suite: latest run `python -m pytest -q tests/test_book_tools.py` — 7 passed (during Chapter 11 build).
- Chapter 9 and 10 each have two test-driven labs; Chapter 11 has two. Each lab checker reported starter exit 1, private reference exit 0, and deliberate mutant exit 1.
- Chapters 9–11 were linted, rendered, and had six representative pages inspected. Their QA manifests report 0 missing embedded fonts.
- `farm_twin/halo/` remains untouched. Private lab reference implementations remain ignored in `docs/book/labs/_reference/`.
- Latest Volume 1 build: 11 chapters, 118 pages, PDF `docs/book/Farm_Twin_Vol1_System.pdf`.

## Completed chapter ledger

| ID | Status | Volume pages | Verification | Commit |
|---|---|---:|---|---|
| ch01 | PASS | 4–14 (11 chapter pages) | lint; book tests 6 passed; 6-page visual QA; no missing fonts | `5e4cc1465b8f654a3b178cc56d1c45689b29f522` |
| ch02 | PASS | 15–26 (12) | lint; book tests 6 passed; 6-page visual QA; no missing fonts | `ff8e86cbddce558c9b65ae260b2b8849b8baa316` |
| ch03 | PASS | 27–36 (10) | lint; book tests 7 passed; 6-page visual QA; no missing fonts | `12bf175c0bdad17cb4833d128b14b64cb6c7e36b` |
| ch04 | PASS | 37–46 (10) | lint; book tests 7 passed; 6-page visual QA; no missing fonts | `09686add2166dc3e32286a4091fc8ff09c38109f` |
| ch05 | PASS | 47–56 (10) | lint; book tests 7 passed; 6-page visual QA; no missing fonts | `39fcca10f06edc5c3b64c46e261ce4a9d529f75b` |
| ch06 | PASS | 57–67 (11) | lint; book tests 7 passed; 2 labs; 6-page visual QA; no missing fonts | `c762596b07ab5a86b69b129e9a541c6a06c1d4db` |
| ch07 | PASS | 68–77 (10) | lint; book tests 7 passed; 1 lab; 6-page visual QA; no missing fonts | `44da9db7879e3616feea3c740f9a782262926a0e` |
| ch08 | PASS | 78–87 (10) | lint; book tests 7 passed; 2 labs; 6-page visual QA; no missing fonts | `369fbf021088732556258a57976c78b9aa17929b` |
| ch09 | PASS | 88–97 (10) | lint; book tests 7 passed; 2 labs; 6-page visual QA; no missing fonts | `02623eb9a403a2fcc4ac4ea5ba5c8d6a85546ba7` |
| ch10 | PASS | 98–107 (10) | lint; book tests 7 passed; 2 labs; 6-page visual QA; no missing fonts | `d7f98c032347a12651bf4f7de0c39e8081574d5f` |
| ch11 | PASS | 108–118 (11) | lint; book tests 7 passed; 2 labs; 6-page visual QA; no missing fonts | `61d254abc674ff5bb025c879b09f74f983880c04` |
| ch12–ch25 | NOT STARTED | NOT MEASURED | NOT RUN | — |

## RESUME_HERE

2026-12-14 13:33 Asia/Kolkata. Chapters 1–11 are drafted, linted, committed, built into Volume 1, and visually sampled. The current Volume 1 PDF has 118 pages. Chapter 11 commit is `61d254abc674ff5bb025c879b09f74f983880c04`. Resume with Chapter 12 (backend/API architecture), then Chapters 13–17 and required Volume 1 appendices; proceed to Volume 2 Chapters 18–25 and its appendices. Preserve all chapter/lab requirements in the user's pasted textbook prompt. The requested total page floor is 330 (Volume 1 >=180, Volume 2 >=150). Do not mark the book complete until both final PDFs, every required lab/checker, appendices, history appendix, full lint/test/build, and final visual QA have been completed. Never implement HALO internals or claim field validation without evidence.
