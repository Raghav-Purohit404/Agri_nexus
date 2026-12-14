# Farm Twin Textbook Build

Two volume, source-grounded textbook project. The renderer is Python-first and uses the repository's installed Playwright/Chromium runtime, local KaTeX assets, Pygments, and bundled DejaVu fonts. No application modules under `farm_twin/` are modified by this publishing work.

## Build and check

```powershell
python tools/build_book.py --volume 1
python tools/build_book.py --volume 2
python tools/book_lint.py docs/book/chapters
python tools/book_labs_check.py lab19_1_scaled_attention
python tools/book_labs_check.py lab19_2_torch_multihead
python tools/book_labs_check.py lab19_3_isab
python tools/book_labs_check.py lab19_4_pma_pooling
python tools/book_labs_check.py lab19_5_tokenizer_masking
python tools/book_labs_check.py lab19_6_partial_pooling
python tools/book_visual_qa.py docs/book/Farm_Twin_Vol1_System.pdf --sample-count 25
python -m pytest -q tests/test_book_tools.py
```

Code blocks that need repository fidelity use `tools/book_snippet.py` at build time and print their file path, inclusive line range, and SHA-256. HALO signatures are extracted from AST with `tools/book_halo_sigs.py`; HALO implementation remains untouched. `docs/book/labs/_reference/` is gitignored and contains private solutions used by the lab checker.

See `BOOK_LEDGER.md` for chapter status and measured page counts. A PDF page count is not evidence of scientific validation.
