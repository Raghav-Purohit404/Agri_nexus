# Lab 19.5 — Mixed observation tokenizer and masking

**Goal and section:** preserve observation semantics in §19 Tokenization of mixed evidence. Estimated time: 90 minutes. Prerequisites: one-hot encoding, masks, and array concatenation.

**Create:** `tokenize(value, sigma, modality, time, provenance, mask, n_modalities, n_provenance)->(B,N,F)` where six fields are `(B,N)` and `F=2+n_modalities+1+n_provenance`. Encode value, log sigma, one-hot modality, time, one-hot provenance. `masked_mean(tokens,mask)->(B,F)` pools only valid observations.

**Steps:** validate aligned fields; reject invalid category IDs and nonpositive sigma for valid records; construct category one-hots; concatenate without dropping time or provenance; compute valid-token mean; perturb a masked token and verify output is unchanged; test empty-set policy.


**Run:** `python -m pytest -q docs/book/labs/lab19_5_tokenizer_masking/test_lab.py`; expected under 1 s. Tests check feature width, mask invariance, invalid sigma, and empty-mask handling.

**Pitfalls:** treat an unobserved value as a measured zero; drop units/provenance; normalize using test statistics; apply mask only after pooling. **Extensions:** add unit and quality-flag embeddings; implement observation dropout with explicit Generator. **Link to HALO:** prepares for `farm_twin/halo/tokenizer.py`; use Chapter 20 for its exact stub contract.
