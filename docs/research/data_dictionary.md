# Research data dictionary

| Field | Meaning |
|---|---|
| event_id, revision_id | Immutable logical event and positive revision number |
| farm_id, plot_id, crop_cycle_id | Pseudonymous scope identifiers |
| source_id, variable, unit | Origin and declared quantity |
| value, measurement_uncertainty | Numeric value or null, and optional standard uncertainty |
| observation_time | Time a completed observation occurred |
| valid_from, valid_to | Interval described by the record |
| forecast_issue_time | Forecast vintage issue time |
| first_available_time | Earliest recorded availability to the decision maker |
| ingestion_time, revision_time | Intake and revision clocks |
| model_version, ensemble_member | Forecast or simulation identity |
| data_quality, missingness_reason | Quality description and reason for null |
| evidence_class, provenance | Observation, forecast, simulation or outcome and existing ValueSource |
| consent_scope | Permitted research purpose |
| integrity_digest | SHA-256 of canonical event content |

All timestamps require offsets. A forecast may describe a future validity interval if its issue and availability precede the cutoff. Observations must have occurred by their availability time. Local agricultural dates should be derived using `Asia/Kolkata` when required. CSV and JSON imports use these field names. Excel imports use the first worksheet and header row.
