# ADR 0003 — Reviewed onboarding, geographic boundaries, and privacy lifecycle

- **Status**: Accepted for Edition 1 implementation
- **Date**: 2026-12-12

## Decision

- Categorize source documents explicitly as soil report, water analysis, yield history, or another declared type. Parsers produce review candidates only. OCR candidates are marked low confidence and cannot be committed without individual user confirmation.
- Capture plot outlines from basemap geographic events in EPSG:4326. Use `pyproj` to transform to EPSG:32643 for Jodhpur area calculations. Never infer geographic coordinates from screen pixels.
- Require recorded document-processing consent before upload. Persist rate-limit counters and append-only audit events in PostgreSQL. Provide an export and deletion workflow; preserve immutable observations by redacting linked plot geometry and retaining tombstones where necessary.

## Consequences and limits

- Soil, water, crop, and plot metadata supplied during onboarding remains user-entered/imported and needs verification unless the user provides measured evidence.
- OCR output is provisional. Searchable PDFs and text/CSV inputs are parsed; scanned PDF rasterization is not available in the current implementation.
- Basemap tiles require an external OpenStreetMap service and attribution. The app uses tile geographic coordinates; screen pixels are never a georeferencing source.
- Append-only observations and audit/consent history survive deletion. Backups and external provider copies remain governed by deployment retention policy.
- These decisions establish application behavior, not legal compliance or scientific validation.
