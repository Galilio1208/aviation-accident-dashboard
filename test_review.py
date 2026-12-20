"""Small counterexamples plus checks against the published workbook outputs."""

import unittest

import pandas as pd

from review import COUNTS, DATE, ID, OUT, PHASE, PURPOSE, TYPE, audit, cohort, compare


def record(key, date="1996-08-14", phase="Cruise", fatal=2, serious=0):
    return {ID: key, DATE: pd.Timestamp(date), TYPE: "Accident", "Country": "United States",
            PURPOSE: "Personal", PHASE: phase, **dict(zip(COUNTS, [fatal, serious, 0, 0]))}


class EventRules(unittest.TestCase):
    def test_id_collision_is_excluded_before_filtering(self):
        rows = [record("x"), record("x", date="2021-01-01"), record("y")]
        events, flagged, _, _ = audit(pd.DataFrame(rows))
        self.assertEqual(list(events.index), ["y"])
        self.assertEqual(flagged.loc["x", "rows"], 2)

    def test_repeated_total_and_conflicting_phase(self):
        rows = [record("x"), record("x", phase="Landing")]
        events, _, _, bridge = audit(pd.DataFrame(rows))
        sample = cohort(events)
        self.assertEqual(len(sample), 1)
        self.assertEqual(sample.loc["x", "phase"], "Unassigned")
        self.assertEqual(bridge.loc[COUNTS[0], "once_per_consistent_id"], 2)
        self.assertEqual(bridge.loc[COUNTS[0], "excel_row_sum"], 4)

    def test_missing_field_does_not_overrule_positive_evidence(self):
        rows = [record("x", fatal=None, serious=1), record("y", fatal=None),
                record("z", fatal=0), record("w", fatal=2), record("w", fatal=0)]
        events, *_ = audit(pd.DataFrame(rows))
        row = compare(cohort(events)).iloc[0]
        self.assertEqual((row.severe, row.unknown), (1, 2))
        self.assertEqual((row.lower_pct, row.upper_pct), (25, 75))

    def test_stress_assigns_only_adverse_unknown_phases(self):
        rows = [record("x"), record("y", fatal=0), record("z", phase="Unknown"),
                record("w", phase="Other", fatal=0)]
        events, *_ = audit(pd.DataFrame(rows))
        row = compare(cohort(events)).loc["Cruise"].iloc[0]
        self.assertAlmostEqual(row.phase_stress_low_pct, 100 / 3)
        self.assertAlmostEqual(row.phase_stress_high_pct, 200 / 3)

    def test_non_integer_injuries_fail(self):
        with self.assertRaises(ValueError):
            audit(pd.DataFrame([record("x", fatal=1.5)]))


class WorkbookRegression(unittest.TestCase):
    def test_bridge(self):
        b = pd.read_csv(OUT / "injury_bridge.csv")
        parts = ["quarantined_row_sum", "unresolved_row_sum",
                 "repeated_value_difference", "once_per_consistent_id"]
        self.assertTrue(b[parts].sum(axis=1).eq(b.excel_row_sum).all())
        self.assertEqual(b.excel_row_sum.tolist(), [50201, 21377, 27478, 441889])

    def test_counts_and_periods(self):
        scope = pd.read_csv(OUT / "scope.csv", index_col=0)["count"]
        self.assertEqual(scope["workbook_rows"], 88889)
        self.assertEqual(scope["quarantined_rows"], 3537)
        self.assertEqual(scope["review_accident_ids"], 27139)
        data = pd.read_csv(OUT / "phase_review.csv")
        years = pd.read_csv(OUT / "yearly_coverage.csv")
        self.assertTrue(years.loc[years.year >= 2008, "populated_phase"].eq(0).all())
        columns = ["accidents", "severe", "unknown"]
        totals = data.groupby("period")[columns].sum()
        self.assertEqual(totals.loc["1982-2000", "accidents"], 27139)
        self.assertTrue((totals.loc["1982-2000"] == totals.drop("1982-2000").sum()).all())


if __name__ == "__main__":
    unittest.main()
