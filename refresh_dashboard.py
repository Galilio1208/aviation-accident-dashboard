"""Check the four selectable cohorts and refresh the case-review planner."""
import argparse
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / "dashboard.html"


def payload():
    periods = {}
    for file in ("phase_review.csv", "coverage_check.csv"):
        with (ROOT / "outputs" / file).open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                group = periods.setdefault(row.pop("period"), [])
                item = {"phase": row.pop("phase")}
                item.update({k: float(v) if v else None for k, v in row.items()})
                if not 0 <= item["severe"] + item["unknown"] <= item["accidents"]:
                    raise ValueError("Conflicting outcome assignment")
                group.append(item)
    for period, group in periods.items():
        if len({x["phase"] for x in group}) != 11 or len(group) != 11:
            raise ValueError(f"Unexpected phase coverage in {period}")
    return periods


def rendered(payload):
    """Replace only the data island in the self-contained HTML report."""
    start = '<script type="application/json" id="data">'
    source = PAGE.read_text(encoding="utf-8")
    if source.count(start) != 1:
        raise ValueError("Missing data element")
    before, rest = source.split(start)
    _, after = rest.split("</script>", 1)
    data = json.dumps(payload, allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    return before + start + data + "</script>" + after


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify without rewriting HTML")
    options = parser.parse_args()
    result = rendered(payload())
    if options.check:
        if result != PAGE.read_text(encoding="utf-8"):
            raise SystemExit("Stale dashboard. Run python refresh_dashboard.py")
        print("Verified embedded dashboard data")
    else:
        PAGE.write_text(result, encoding="utf-8")
        print("Refreshed dashboard.html")
