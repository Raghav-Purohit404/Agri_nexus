# Developer Action Items & Required Developer Inputs

This document tracks all external dependencies, credentials, services, real-world data, and expert sign-offs required from the developer or domain specialists.

---

## 1. Local Services & Container Daemons
- [ ] **Docker PostGIS 16 Daemon (Unblocks W0-2)**:
  - Command: `docker compose up -d postgis`
  - Connection string: `postgresql+psycopg://farm_twin:farm_twin_local_dev@localhost:5432/farm_twin`
  - Validation: Run `pytest tests/test_migrations.py` to verify live upgrade, downgrade, and ORM schema divergence.

## 2. API Keys & Provider Accounts (Wave 2-C / Wave 4-B)
- [ ] **Open-Meteo**: Commercial API key if exceeding standard non-commercial rate limits (default free endpoint works for pilot tests).
- [ ] **NASA POWER**: No authentication required; verify institutional rate limits.
- [ ] **Copernicus Data Space Ecosystem (CDSE)**: CDSE S3 / OData credentials for automated Sentinel-2 L2A tile downloads.
- [ ] **SoilGrids (ISRIC)**: REST API endpoint verification for pilot coordinates (26.2389 N, 73.0243 E).

## 3. Real Field Data & Calibration Datasets (Wave 6-C / Rule R1 / V2-15)
- [ ] **Jodhpur Pilot Site Boundary Polygons**: Ground-truth coordinates for Plots 1, 2, 3 (800 / 600 / 1300 sq ft).
- [ ] **Soil Core Lab Results**: Measured bulk density, texture (sand/silt/clay fractions), organic carbon (SOC %), electrical conductivity ($EC_e$), pH.
- [ ] **Weather Station On-Site Telemetry**: Local tipping-bucket rain gauge and temp/RH sensor stream for gap-filling Open-Meteo.
- [ ] **Harvest Yield & Biomass**: End-of-season weighed dry grain yield and harvest index. (`validated` status stays `false` until this is ingested).

## 4. Domain & Agronomist Sign-offs (Wave 1-B / Wave 2-B)
- [ ] **Rajasthan Arid Crop Spacing**: Verify default in-row and between-row spacings for pearl millet (bajra), cluster bean (guar), moth bean, mustard, and cumin.
- [ ] **Salinity Thresholds**: Verify Maas-Hoffman threshold ($EC_e$) and slope ($b$) for local pearl millet and mustard cultivars.
- [ ] **Gypsum Requirement**: Local agricultural university agronomy extension formula for alkali reclamation in Jodhpur soils.

## 5. HALO Implementation Sequence (README_HALO.md)
When training the neural amortized posterior with PyTorch >= 2.2 / Python >= 3.12:
- [ ] **M0**: Prior transforms and hyperpriors (`prior.py`)
- [ ] **M1**: PoC Same-Simulator Wheat Benchmark (`poc_baseline.py`)
- [ ] **M2**: Set Transformer observation encoder (`encoder.py`, `tokenizer.py`)
- [ ] **M3**: Flow Matching / Normalizing Flow posterior (`flows.py`)
- [ ] **M4**: Context conditioning with soil/climate/management (`context.py`)
- [ ] **M5**: Simulation-based calibration & TARP coverage verification (`diagnostics.py`)
- [ ] **M6**: Multi-level hierarchical pooling across plots (`hierarchy.py`)
- [ ] **M7**: Active sensing EIG & EVSI ranking (`design.py`)
