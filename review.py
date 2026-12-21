"""Reconcile Excel's row metrics, quarantine suspect keys and compare accident phases."""

from pathlib import Path

import pandas as pd

from chart import render

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
ID, DATE, TYPE = "Event.Id", "Event.Date", "Investigation.Type"
PHASE, PURPOSE = "Broad.phase.of.flight", "Purpose.of.flight"
FATAL, SERIOUS = "Total.Fatal.Injuries", "Total.Serious.Injuries"
COUNTS = [FATAL, SERIOUS, "Total.Minor.Injuries", "Total.Uninjured"]


def load_workbook():
    with pd.ExcelFile(ROOT / "Aviation_Dashboard.xlsx", engine="openpyxl") as book:
        data = book.parse("Data", dtype={ID: str}, usecols=[
            ID, DATE, TYPE, "Country", PURPOSE, PHASE, *COUNTS,
        ])
        kpi = book.parse("KPI", header=None)
    # Compare to cached, unfiltered pivot values. Do not refresh or mutate the file.
    for label, series in [("Count of " + ID, data[ID]), *[
            ("Sum of " + field, data[field]) for field in COUNTS]]:
        match = kpi.eq(label).stack()
        row, col = match[match].index.item()
        expected = series.count() if label.startswith("Count") else series.sum()
        if kpi.iat[row + 1, col] != expected:
            raise ValueError(f"Excel reconciliation failed for {label}")
    return data


def audit(data):
    if data[[ID, DATE, TYPE]].isna().any().any():
        raise ValueError("Missing event ID, date or investigation type")
    values = data[COUNTS]
    if (values.lt(0) | values.mod(1).gt(0)).any().any():
        raise ValueError("Injury and uninjured counts must be nonnegative integers")

    by_id = data.groupby(ID)
    keys = by_id.agg(rows=(DATE, "size"), dates=(DATE, "nunique"),
                     types=(TYPE, "nunique"), first_date=(DATE, "min"), last_date=(DATE, "max"))
    ambiguous = keys.loc[(keys.dates > 1) | (keys.types > 1)]
    flagged = data[ID].isin(ambiguous.index)
    annual = (data.assign(flagged=flagged)
              .groupby(data[DATE].dt.year.rename("year"))
              .agg(rows=(ID, "size"), distinct_ids=(ID, "nunique"),
                   flagged_rows=("flagged", "sum"), populated_phase=(PHASE, "count"),
                   populated_fatal=(FATAL, "count"), populated_serious=(SERIOUS, "count")))
    good = data.loc[~flagged]
    group = good.groupby(ID)
    size = group.size()
    events = group[[TYPE, DATE]].first()
    events["rows"] = size
    # Require every associated row to agree before assigning a shared label.
    for field in [PHASE, PURPOSE, "Country"]:
        complete = group[field].count().eq(size)
        events[field] = group[field].first().where(complete & group[field].nunique().eq(1))

    audit_rows = []
    for field in COUNTS:
        counts = group[field]
        # Preserve unknowns. A copied total on two aircraft rows may double count people.
        consistent = counts.nunique().eq(1) & counts.count().eq(size)
        events[field] = counts.first().where(consistent)
        audit_rows.append({
            "field": field, "excel_row_sum": data[field].sum(),
            "missing_rows": data[field].isna().sum(),
            "quarantined_row_sum": data.loc[flagged, field].sum(),
            "unresolved_ids": (~consistent).sum(),
            "unresolved_row_sum": good.loc[~good[ID].isin(consistent[consistent].index), field].sum(),
            "repeated_value_difference": (events[field] * (size - 1)).sum(),
            "once_per_consistent_id": events[field].sum(),
        })
    return events, ambiguous, annual, pd.DataFrame(audit_rows).set_index("field").astype(int)


def cohort(events, start=1982, end=2000):
    selected = events.loc[
        events[TYPE].eq("Accident") & events[DATE].dt.year.between(start, end)
        & events.Country.eq("United States") & events[PURPOSE].eq("Personal")
    ].copy()
    selected["phase"] = selected[PHASE].replace(["Unknown", "Other"], None).fillna("Unassigned")
    selected["severe"] = (selected[FATAL] > 0) | (selected[SERIOUS] > 0)
    selected["unresolved"] = ~selected.severe & selected[[FATAL, SERIOUS]].isna().any(axis=1)
    return selected


def compare(selected, periods=((1982, 2000), (1982, 1991), (1992, 2000))):
    result = []
    for start, end in periods:
        subset = selected.loc[selected[DATE].dt.year.between(start, end)]
        table = subset.groupby("phase").agg(
            accidents=("rows", "size"), severe=("severe", "sum"), unknown=("unresolved", "sum"))
        table["lower_pct"] = 100 * table.severe / table.accidents
        table["upper_pct"] = 100 * (table.severe + table.unknown) / table.accidents
        # Adversarial assignment for one phase at a time. The extremes for distinct
        # phases need not be possible simultaneously.
        unassigned = subset.loc[subset.phase == "Unassigned"]
        possible_severe = unassigned.severe.sum() + unassigned.unresolved.sum()
        possible_mild = len(unassigned) - unassigned.severe.sum()
        known = table.index != "Unassigned"
        table["phase_stress_low_pct"] = (
            100 * table.severe / (table.accidents + possible_mild)).where(known)
        table["phase_stress_high_pct"] = (
            100 * (table.severe + table.unknown + possible_severe)
            / (table.accidents + possible_severe)).where(known)
        table.insert(0, "period", f"{start}-{end}")
        result.append(table.sort_values("accidents", ascending=False))
    return pd.concat(result)


def main():
    data = load_workbook()
    events, ambiguous, annual, injury = audit(data)
    selected = cohort(events)
    phases = compare(selected)
    OUT.mkdir(exist_ok=True)
    # Keep sparse later vintages separate from the main comparison.
    later = compare(cohort(events, 2001, 2007), periods=[(2001, 2007)])
    later.to_csv(OUT / "coverage_check.csv", float_format="%.3f")
    annual.to_csv(OUT / "yearly_coverage.csv")
    ambiguous.to_csv(OUT / "quarantined_ids.csv")
    injury.to_csv(OUT / "injury_bridge.csv")
    phases.to_csv(OUT / "phase_review.csv", float_format="%.3f")
    summary = pd.Series({
        "workbook_rows": len(data), "accident_rows": data[TYPE].eq("Accident").sum(),
        "incident_rows": data[TYPE].eq("Incident").sum(), "distinct_ids": data[ID].nunique(),
        "quarantined_ids": len(ambiguous), "quarantined_rows": ambiguous.rows.sum(),
        "remaining_ids": len(events), "remaining_multirow_ids": (events.rows > 1).sum(),
        "remaining_accident_ids": events[TYPE].eq("Accident").sum(),
        "review_accident_ids": len(selected), "review_severe": selected.severe.sum(),
        "review_unresolved_outcome": selected.unresolved.sum(),
    }, name="count").rename_axis("measure")
    summary.to_csv(OUT / "scope.csv")
    print(summary.to_string())
    render(phases[phases.period == "1982-2000"], OUT / "phase_review.svg")


if __name__ == "__main__":
    main()
