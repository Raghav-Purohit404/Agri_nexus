from farm_twin.data.ingestion.tabular_import import import_tabular, validate_record


def test_price_and_tariff_are_required_configurable_values_with_review_provenance():
    result = import_tabular(
        b"market,commodity,price_inr_per_quintal,observed_on\nMANDI-A,wheat,NOT_MEASURED,2026-04-01\n",
        filename="prices.csv", category="mandi_prices", dataset_id="fixture-sha",
    )
    assert result["status"] == "REVIEW_REQUIRED"
    assert result["records"][0]["price_inr_per_quintal"] is None
    assert "NOT MEASURED" in result["issues"][0]["message"]
    assert result["records"][0]["provenance"]["source"] == "IMPORTED"


def test_out_of_range_and_missing_required_units_are_rejected():
    bad = validate_record("soil_moisture", {"theta_m3_m3": 1.2, "observed_at": "2026-01-01"})
    assert {issue["code"] for issue in bad} >= {"out_of_range"}
    missing = validate_record("PAR", {"observed_at": "2026-01-01"})
    assert {issue["code"] for issue in missing} >= {"missing_required"}


def test_csv_import_is_review_only_and_hashes_source():
    data = b"observed_at,cover_fraction\n2026-01-01,0.42\n"
    result = import_tabular(data, filename="canopy.csv", category="canopy", dataset_id=None)
    assert result["dataset_id"]
    assert result["records"][0]["cover_fraction"] == 0.42
    assert result["records"][0]["review_status"] == "PENDING_CONFIRMATION"
    assert result["records"][0]["provenance"]["source"] == "IMPORTED"
