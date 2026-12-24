"""Executable protocol boundaries, imported records and decision trees."""

import json

import pytest

from farm_twin.research.decisions import Branch, Information, Node, solve_tree
from farm_twin.research.intake import read_events
from farm_twin.research.providers import read_index
from farm_twin.research.reporting import export_frontier
from farm_twin.research.experiments.run import heat_benchmark, finance_benchmark
from farm_twin.research.heat_study import evaluate_heat
from farm_twin.research.stress_study import compare_search


def test_deadline_tree_and_coherence():
    nodes = {"root": Node(.3, (Information("ask", .04, .67, (Branch(.5, .5), Branch(.5, .1))),))}
    assert solve_tree(nodes, "root", horizon=1, false_alarm=1, miss=4)[0] == "ask"
    assert solve_tree(nodes, "root", horizon=0, false_alarm=1, miss=4)[0] == "WARN_NOW"
    nodes["root"] = Node(.3, (Information("bad", 0, 1, (Branch(1, .8),)),))
    with pytest.raises(ValueError):
        solve_tree(nodes, "root", horizon=1, false_alarm=1, miss=4)


def test_ingestion_and_index_reject_invalid(tmp_path):
    path = tmp_path / "events.json"
    path.write_text('[1]', encoding="utf8")
    with pytest.raises(ValueError):
        read_events(path)
    path.write_text('[]', encoding="utf8")
    rows, h = read_events(path)
    assert not rows and len(h) == 64
    climate = tmp_path / "index.csv"
    climate.write_text('period,index,value,available_at,source\n2023-01,ENSO,,2023-02-01T00:00:00+00:00,synthetic\n', encoding="utf8")
    assert read_index(climate)[0].value is None


def test_report_and_study_outputs(tmp_path):
    (tmp_path / "results.json").write_text(json.dumps(heat_benchmark()), encoding="utf8")
    csv, svg = export_frontier(tmp_path)
    assert csv.exists() and svg.exists()
    assert finance_benchmark()["kg"] == 120
    assert evaluate_heat(42)["cases"] == 192
    search = compare_search(42)
    assert "qcbm" in search["methods"]
