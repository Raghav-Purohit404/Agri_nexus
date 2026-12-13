from tools.make_sbom import build_sbom


def test_sbom_contains_purls_and_declares_license_metadata_or_noassertion():
    report = build_sbom([
        {"name": "good_pkg", "version": "1.2.3", "license": "MIT"},
        {"name": "unknown_pkg", "version": "2.0"},
    ])
    components = {item["name"]: item for item in report["components"]}
    assert components["good_pkg"]["purl"] == "pkg:pypi/good-pkg@1.2.3"
    assert components["good_pkg"]["licenses"][0]["license"]["name"] == "MIT"
    assert components["unknown_pkg"]["licenses"][0]["license"]["name"] == "NOASSERTION"
    assert report["serialNumber"].startswith("urn:uuid:")
