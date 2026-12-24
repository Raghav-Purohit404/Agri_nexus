"""Replay adaptive rainfall evaluation from cached Open-Meteo daily JSON files."""
import argparse
import json
from pathlib import Path

from farm_twin.research.adaptive_climate import nested_evaluation
from farm_twin.research.climate_benchmark import open_meteo_annual


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--first-test-year", type=int, default=2021)
    args = parser.parse_args()
    results = {}
    for path in sorted(args.cache.glob("*.json")):
        records, digest = open_meteo_annual(path, path.stem)
        evaluation = nested_evaluation({r.year: r.rain_mm for r in records},
                                       first_test_year=args.first_test_year)
        results[path.stem] = {"sha256": digest, "annual_records": len(records), **evaluation}
    if not results:
        parser.error("no cached JSON files found")
    print(json.dumps(results, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
