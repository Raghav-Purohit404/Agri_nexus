# Farm Twin textbook implementation ledger

Last updated: 2026-12-14 15:51 Asia/Kolkata

## Final edition measurements

- Volume 1, *The System*: 17 chapters, 180 PDF pages. Required floor: 180. **PASS**.
- Volume 2, *HALO, Critique and Quantum*: 8 chapters, 197 PDF pages. Required floor: 150. **PASS**.
- Combined edition: 377 pages. Required floor: 330. **PASS**.
- Final PDF SHA-256: Volume 1 `b27d7f976ce8766c848b01dd27c564194e5cee07c0807f17fd504ffb554fb9f6`; Volume 2 `cbf3a71c1d25b9dfc57e9a7912bb7d7988c17fa3d4452ceaa41043107d1826a9`.
- PDF visual QA: 25 deterministic random pages rendered and reviewed per volume. Each manifest reports an outline and zero font entries missing embedded programs. Contact sheets and JSON reports are in `docs/book/qa/final_vol1/` and `docs/book/qa/final_vol2/`.
- Book structure lint: `python tools/book_lint.py` — 25 chapters passed.
- Book tooling tests: `python -m pytest -q tests/test_book_tools.py tests/test_book_halo_signature_chapter.py` — 12 passed.
- Lab gates: 39 labs passed starter-fails / private-reference-passes / deliberate-mutant-fails. Torch labs used `.book-labs/torch311/Scripts/python.exe`; other labs used the project Python 3.11 executable. Private references remain gitignored.
- Full application test suite, real PostGIS suite, Ruff and mypy were **NOT RUN as part of this final book-publishing pass**; this edition's measured tests above are the book-specific checks.
- The publishing renderer uses the project's existing Playwright/Chromium bridge. No farm application source or HALO implementation was changed. `farm_twin/halo/` remains an unimplemented skeleton.

## Chapter ledger

| ID | Status | Verification | Commit |
|---|---|---|---|
| ch01 | PASS | lint; book tests; six-page visual sample; embedded fonts | `5e4cc1465b8f654a3b178cc56d1c45689b29f522` |
| ch02 | PASS | lint; book tests; six-page visual sample; embedded fonts | `ff8e86cbddce558c9b65ae260b2b8849b8baa316` |
| ch03 | PASS | lint; book tests; six-page visual sample; embedded fonts | `12bf175c0bdad17cb4833d128b14b64cb6c7e36b` |
| ch04 | PASS | lint; book tests; six-page visual sample; embedded fonts | `09686add2166dc3e32286a4091fc8ff09c38109f` |
| ch05 | PASS | lint; book tests; six-page visual sample; embedded fonts | `39fcca10f06edc5c3b64c46e261ce4a9d529f75b` |
| ch06 | PASS | lint; two lab gates; book tests; visual sample | `c762596b07ab5a86b69b129e9a541c6a06c1d4db` |
| ch07 | PASS | lint; lab gate; book tests; visual sample | `44da9db7879e3616feea3c740f9a782262926a0e` |
| ch08 | PASS | lint; two lab gates; book tests; visual sample | `369fbf021088732556258a57976c78b9aa17929b` |
| ch09 | PASS | lint; two lab gates; book tests; visual sample | `02623eb9a403a2fcc4ac4ea5ba5c8d6a85546ba7` |
| ch10 | PASS | lint; two lab gates; book tests; visual sample | `d7f98c032347a12651bf4f7de0c39e8081574d5f` |
| ch11 | PASS | lint; two lab gates; book tests; visual sample | `61d254abc674ff5bb025c879b09f74f983880c04` |
| ch12 | PASS | lint; chapter PDF visual sample | `87acafd86bf51cb38b09558e856e9b79f333ba81` |
| ch13 | PASS | lint; chapter PDF visual sample | `a9048eac01c5040c1979ef9db56d2a8e717ea011` |
| ch14 | PASS | lint; chapter PDF visual sample | `b69642650d173151d4f8067f07a17b27130c87be` |
| ch15 | PASS | lint; chapter PDF visual sample | `7df9629800f8e211ebf3e670ae336a53d232becb` |
| ch16 | PASS | lint; chapter PDF visual sample | `28af375c04bed9a4b00d540e2124872173ab7ee7` |
| ch17 | PASS | lint; chapter PDF visual sample | `1d2f7a03a226372c6d2b5d29cb3a81454c52f0ba` |
| ch18 | PASS | lint; six lab gates; diagnostic correction; rendered and visually sampled | `61c9af644e2489bfd62f39d4ef7c33e310922e64`, correction `6709205637cc9d2eb36fcfad3251a42386785d52` |
| ch19 | PASS | lint; six lab gates; rendered and visually sampled | `a7d087744a88be0e28123e467b17269de2ae6ba0` |
| ch20 | PASS | AST signature freshness; eight milestone lab gates; rendered and visually sampled | `970ea95501426b9d1ec543e97812455458190cb8` |
| ch21 | PASS | lint; three lab gates; included in final Volume 2 visual sample | `edf2127cf218ea757f543189621cdca33655227c` |
| ch22 | PASS | lint; two lab gates; included in final Volume 2 visual sample | `3855a4b95fc73dd7a55524d1389907a1c84ca8ee` |
| ch23 | PASS | lint; included in final Volume 2 visual sample | `86a8d2244caad1a637e1e5730dac6f06758e0e18` |
| ch24 | PASS | lint; included in final Volume 2 visual sample | `0fae176d51a50b1aea5fd4925968fc6fb7d20f05` |
| ch25 | PASS | lint; three lab gates; included in final Volume 2 visual sample | `eba30f78d4cf9534301afeb070560526e449b36b` |

## Scope and evidence boundary

This is a research and implementation guide, not evidence that the Farm Twin is validated for operational recommendations. The supplied wheat fixture supports only its specified case. Other crop configurations may remain placeholders. Agrivoltaic crop response, PlotPure field performance, soil chemistry transfer and HALO inference are not claimed as experimentally validated. Quantum labs are local toy demonstrations and make no hardware or advantage claim. Appendix C is generated from the current Python source tree and is a navigation index, not a claim that each listed function is complete.

## Final publishing checkpoint

2026-12-14 15:51 Asia/Kolkata. Chapters 1–25, required appendices and both final PDFs are built. No HALO internals were implemented. The next software milestone remains whatever the repository's current status ledger identifies; this book does not mark application implementation work complete.
