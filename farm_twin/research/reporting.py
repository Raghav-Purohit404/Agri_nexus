"""Render research bundle tables and simple plots from recorded results."""
import csv
from html import escape
import json
from pathlib import Path


def export_frontier(bundle: Path) -> tuple[Path, Path]:
    results = json.loads((bundle / "results.json").read_text(encoding="utf8"))
    if "sensitivity" in results:
        rows = results["sensitivity"]
    elif "frontier" in results:
        rows = [{"timely": r["timely"], "action": r["action"], "ask_loss": r["losses"]["ASK_FARMER"]}
                for r in results["frontier"]]
    else:
        raise ValueError("bundle has no frontier or sensitivity table")
    table = bundle / "table.csv"
    with table.open("w", newline="", encoding="utf8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    xkey, ykey = (("actual_cut_probability", "mean_gain") if "sensitivity" in results else ("timely", "ask_loss"))
    xs, ys = [r[xkey] for r in rows], [r[ykey] for r in rows]
    low, high = min(ys), max(ys)
    span = high-low or 1
    points = " ".join(f"{50+480*x:.2f},{245-180*(y-low)/span:.2f}" for x, y in zip(xs, ys))
    svg = bundle / "figure.svg"
    svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 580 300">'
                   f'<rect width="580" height="300" fill="white"/><path d="M50 60 V245 H530" fill="none" stroke="#455"/>'
                   f'<polyline points="{points}" stroke="#287c56" stroke-width="3" fill="none"/>'
                   f'<text x="50" y="35" font-size="16">{escape(ykey)} by {escape(xkey)}</text>'
                   f'<text x="50" y="280" font-size="13">Synthetic research results</text></svg>', encoding="utf8")
    return table, svg
