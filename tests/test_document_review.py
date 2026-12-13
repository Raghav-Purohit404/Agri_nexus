from farm_twin.data.ingestion.document_review import parse_document


def test_soil_csv_uses_soil_fields_and_requires_confirmation() -> None:
    result = parse_document("soil_report", "lab.csv", "text/csv", b"pH,EC (dS/m),Organic Carbon (%)\n7.8,1.2,0.4\n")
    fields = {item["field"]: item for item in result["candidates"]}
    assert set(fields) == {"ph", "electrical_conductivity", "organic_carbon"}
    assert fields["ph"]["value"] == 7.8
    assert fields["electrical_conductivity"]["unit"] == "dS/m"
    assert all(item["needs_confirmation"] is True for item in fields.values())
    assert result["status"] == "REVIEW_REQUIRED"


def test_water_and_yield_history_have_distinct_category_mappings() -> None:
    water = parse_document("groundwater_quality", "water.csv", "text/csv", b"EC (dS/m),SAR,Boron (mg/L)\n2.1,5.4,0.3\n")
    yield_history = parse_document("crop_cultivation", "yield.csv", "text/csv", b"Crop,Variety,Harvest date,Yield,Yield unit\nwheat,HD-2967,2026-04-10,3.2,t/ha\n")
    assert {item["field"] for item in water["candidates"]} == {"electrical_conductivity", "sar", "boron"}
    assert {item["field"] for item in yield_history["candidates"]} == {"crop", "cultivar", "harvest_date", "yield", "yield_unit"}


def test_ocr_candidates_are_low_confidence_and_never_auto_confirmed(monkeypatch) -> None:
    from PIL import Image
    import pytesseract
    monkeypatch.setattr(pytesseract, "image_to_string", lambda image: "pH: 7.1\nEC: 2.0")
    import io
    output = io.BytesIO()
    Image.new("RGB", (8, 8), "white").save(output, format="PNG")
    result = parse_document("soil_report", "scan.png", "image/png", output.getvalue())
    assert result["status"] == "REVIEW_REQUIRED"
    assert result["candidates"]
    assert all(item["confidence"] <= 0.35 and item["needs_confirmation"] for item in result["candidates"])
