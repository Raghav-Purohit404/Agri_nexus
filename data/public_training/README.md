# Public regional agricultural data

Downloaded through `tools/fetch_public_training_data.py` on 2026-12-22. Source
response and artifact hashes, query parameters, dates and transformations are in
the adjacent `.provenance.json` files.

## NASA POWER daily weather

`nasa_power_jodhpur_daily_1981_2024.csv` contains 16,071 dates from 1981-01-01
through 2024-12-31 at 26.2389 N, 73.0243 E. It has daily max/min temperature,
precipitation, shortwave radiation, mean relative humidity and 10 m wind. The
NASA POWER point series is gridded meteorology at roughly 0.5-degree scale.
It is imported regional forcing and can support weather-generator or simulator
work. It is not a Jodhpur station record or a measurement on the pilot plots.
NASA returned missing shortwave radiation for all 1,095 dates in 1981-1983.
Those values remain null. Complete daily records for runs requiring every
listed field begin in 1984, giving 41 complete calendar years through 2024.

Source documentation is at <https://power.larc.nasa.gov/docs/services/api/temporal/daily/>.
Use attribution to NASA POWER. NASA POWER's daily service documents data from
1981 onward and the specified time standard is UTC.

## District crop statistics

`india_district_crop_apy_1997_2021.parquet` is a normalized mirror of the
Government of India's Directorate of Economics & Statistics / OGD district,
season and crop area and production series. It contains 345,375 records, with
the mirror reporting coverage 1997-2021. The upstream record is stated as
Government Open Data License - India. The local copy was fetched from
IndiaSets, not directly from the government resource, and should be compared
with the publisher copy before being used as published evidence.

`jodhpur_wheat_rabi_district_yield_1997_2021.csv` selects the records where
state is Rajasthan, district is Jodhpur, crop is Wheat and season is Rabi. It
contains 23 reported crop years, 1997-98 through 2019-20. The records describe
district aggregates. They are not observations from the digital-twin pilot
plots and are not independent plot validation.

Official catalog:
<https://data.gov.in/catalog/district-wise-season-wise-crop-production-statistics-0>

Downloaded normalized mirror:
<https://indiasets.org/datasets/ds_ogd_india_district_crop_apy/>

## Appropriate use

These inputs are enough to test ingestion, provenance, coarse regional
descriptive analysis and a strictly season-blocked district-level baseline.
They do not provide hundreds of Jodhpur plot-seasons, field irrigation,
measured soil-water trajectories, cultivar/management detail, crop-stage dates,
archived forecasts, farmer response timing, or economic transactions. They
cannot pass the project's FastTwin promotion gate or validate the pilot claims.
Do not train and report a plot-level model from this one district series.

The only available Jodhpur wheat target has 23 annual records. A predictor fit
using this target would have low power and should be labeled an exploratory
district-scale hindcast. Split complete years, keep all preprocessing inside
each training fold, and compare with the simple historical mean. NASA weather
is a retrospective gridded product and cannot be used as an archived issue-time
forecast for FT01.
