from unittest import TestCase

from decision_mcp.calculations import BreakEven, Compare, Experiment, Overlap, Pricing, Sensitivity


class Calculations(TestCase):
    def test_break_even(self):
        def units(revenue, cost, fixed=950):
            return BreakEven(
                fixed_cost=fixed, revenue_per_unit=revenue, variable_cost_per_unit=cost
            ).run()["units_to_cover_cost"]

        self.assertEqual(units(30, 18), 80)
        self.assertEqual(units("0.3", "0.2", "0.4"), 4)
        self.assertEqual(units(10, 1, 0), 0)
        self.assertIsNone(units(10, 10))
        self.assertIsNone(units(9, 10))
        for bad in (-1, "NaN", "1.23456", True):
            with self.assertRaises(ValueError):
                units(bad, 0)

    def test_comparison(self):
        a = {"name": "A", "eligible": 500, "lift_points": 12}
        b = {"name": "B", "eligible": 200, "lift_points": 20}

        def compare(other):
            return Compare(unit="orders", window="week", scenarios=[a, other]).run()

        self.assertEqual(compare(b)["estimated_incremental"], {"A": "60", "B": "40"})
        self.assertEqual(compare(b | {"lift_points": 30})["highest_estimates"], ["A", "B"])
        with self.assertRaises(ValueError):
            compare(a)
        move = {"eligible": 500, "low_points": 8, "high_points": 12, "alternative_incremental": 55}
        self.assertEqual(
            Sensitivity(**move).run(),
            {"tie_points": 11, "incremental_range": ["40", "60"], "comparison": "overlap_or_tie"},
        )
        with self.assertRaises(ValueError):
            Sensitivity(**(move | {"low_points": 13})).run()

    def test_switching_and_bounds(self):
        case = {
            "current_new": 100,
            "proposed_new": 140,
            "current_price": 50,
            "proposed_price": 40,
            "existing_switching": 80,
        }
        self.assertEqual(
            Pricing(**case).run(),
            {
                "new_cohort_change": "600",
                "lost_to_switching": "800",
                "net_revenue_change": "-200",
                "max_switches_without_loss": 60,
            },
        )
        with self.assertRaises(ValueError):
            Pricing(**(case | {"proposed_price": 51})).run()
        self.assertEqual(
            Overlap(population=100, count_a=70, count_b=65).run(), {"minimum": 35, "maximum": 65}
        )
        with self.assertRaises(ValueError):
            Overlap(population=100, count_a=101, count_b=1).run()

    def test_experiment(self):
        control = {
            "assigned": 1000,
            "successes": 100,
            "missing_outcomes": 15,
            "guardrail_events": 2,
        }
        treatment = {
            "assigned": 1000,
            "successes": 125,
            "missing_outcomes": 5,
            "guardrail_events": 5,
        }

        def evaluate(**changes):
            return Experiment(
                control=control,
                treatment=treatment | changes,
                minimum_lift_points=2,
                max_extra_events_per_1000=2,
            ).run()

        result = evaluate()
        self.assertEqual(result["lift_bounds_points"], [1, 3])
        self.assertEqual(result["metric"], "inconclusive")
        self.assertFalse(result["guardrail_pass"])
        self.assertFalse(evaluate(successes=135)["rule_pass"])
        self.assertTrue(evaluate(successes=135, guardrail_events=4)["rule_pass"])
        self.assertEqual(evaluate(successes=110)["metric"], "fail")
        with self.assertRaises(ValueError):
            evaluate(successes=996)
