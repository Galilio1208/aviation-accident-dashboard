"""Check cohort isolation and missingness extremes in the case-review planner."""
import unittest

from refresh_dashboard import PAGE, payload, rendered


class CasePlanner(unittest.TestCase):
    def test_supplemental_period_is_separate(self):
        rows = payload()
        self.assertEqual(list(rows), ["1982-2000", "1982-1991", "1992-2000", "2001-2007"])
        for period, expected in [("1982-2000", (27139, 8952, 76)), ("2001-2007", (7558, 2419, 5122))]:
            self.assertEqual(tuple(sum(r[k] for r in rows[period]) for k in
                                   ("accidents", "severe", "unknown")), expected)

    def test_uncertainty_intervals(self):
        for group in payload().values():
            for r in group:
                low, high = r["lower_pct"], r["upper_pct"]
                self.assertAlmostEqual(low, 100 * r["severe"] / r["accidents"], delta=0.00051)
                self.assertAlmostEqual(high, 100 * (r["severe"] + r["unknown"]) / r["accidents"],
                                       delta=0.00051)
                if r["phase"] != "Unassigned":
                    self.assertLessEqual(r["phase_stress_low_pct"], low)
                    self.assertGreaterEqual(r["phase_stress_high_pct"], high)

    def test_bounds_separate_then_overlap(self):
        for period, group in payload().items():
            phases = {r["phase"]: r for r in group}
            separated = phases["Landing"]["phase_stress_high_pct"] < phases["Maneuvering"]["phase_stress_low_pct"]
            self.assertEqual(separated, period != "2001-2007")

    def test_dashboard_matches_current_inputs(self):
        self.assertEqual(rendered(payload()), PAGE.read_text(encoding="utf-8"))
