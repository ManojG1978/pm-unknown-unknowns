"""Pure calculations. No account, network or data store required."""

from decimal import Decimal
from fractions import Fraction
from math import ceil
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StrictBool, model_validator

Count = Annotated[int, Field(strict=True, ge=0, le=10**12)]
Population = Annotated[int, Field(strict=True, gt=0, le=10**12)]
Money = Annotated[Decimal, Field(ge=0, max_digits=16, decimal_places=4)]
Points = Annotated[Decimal, Field(ge=-100, le=100, max_digits=9, decimal_places=6)]
Tally = Annotated[int, Field(strict=True, ge=0, le=10**4)]
Label = Annotated[str, Field(min_length=1, max_length=80)]


class Inputs(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class BreakEven(Inputs):
    """Calculate required incremental units to cover a fixed cost. All inputs use one currency and window."""

    fixed_cost: Money
    revenue_per_unit: Money
    variable_cost_per_unit: Money

    def run(self):
        margin = self.revenue_per_unit - self.variable_cost_per_unit
        units = None if margin <= 0 else ceil(Fraction(self.fixed_cost) / Fraction(margin))
        return {
            "contribution_per_unit": str(margin),
            "units_to_cover_cost": units,
            "positive_margin": margin > 0,
        }


class Scenario(Inputs):
    name: Label
    eligible: Population
    lift_points: Points = Field(
        description="Absolute percentage point change among all eligible units."
    )


class Compare(Inputs):
    """Compare incremental outcomes against a common baseline. Use one period and outcome unit."""

    unit: Label
    window: Label
    scenarios: list[Scenario] = Field(min_length=2, max_length=12)

    def run(self):
        estimates = {s.name: s.eligible * s.lift_points / 100 for s in self.scenarios}
        if len(estimates) != len(self.scenarios):
            raise ValueError("Duplicate scenario names")
        return {
            "unit": self.unit,
            "window": self.window,
            "estimated_incremental": {k: str(v) for k, v in estimates.items()},
            "highest_estimates": [k for k, v in estimates.items() if v == max(estimates.values())],
        }


class Sensitivity(Inputs):
    """Compare low and high absolute lift assumptions with an alternative's incremental outcome count."""

    eligible: Population
    low_points: Points
    high_points: Points
    alternative_incremental: Count

    def run(self):
        if self.low_points > self.high_points:
            raise ValueError("Inverted range")
        low = self.low_points * self.eligible / 100
        high = self.high_points * self.eligible / 100
        target = self.alternative_incremental
        return {
            "incremental_range": [str(low), str(high)],
            "tie_points": round(100 * target / self.eligible, 6),
            "comparison": "above"
            if low > target
            else "below"
            if high < target
            else "overlap_or_tie",
        }


class Pricing(Inputs):
    """Compare gross revenue for two acquisition plans including existing accounts switching to a cheaper price. Excludes costs and churn."""

    current_new: Count
    proposed_new: Count
    current_price: Money
    proposed_price: Money
    existing_switching: Count

    def run(self):
        drop = self.current_price - self.proposed_price
        if drop < 0:
            raise ValueError("Expected a cheaper or equal price")
        delta = self.proposed_new * self.proposed_price - self.current_new * self.current_price
        loss = drop * self.existing_switching
        return {
            "new_cohort_change": str(delta),
            "lost_to_switching": str(loss),
            "net_revenue_change": str(delta - loss),
            "max_switches_without_loss": int(delta // drop) if drop > 0 and delta >= 0 else None,
        }


class Overlap(Inputs):
    """Bound overlap of two distinct-member counts from the same cohort and window. Never mix events with people."""

    population: Population
    count_a: Count
    count_b: Count

    def run(self):
        if max(self.count_a, self.count_b) > self.population:
            raise ValueError("Count exceeds population")
        return {
            "minimum": max(0, self.count_a + self.count_b - self.population),
            "maximum": min(self.count_a, self.count_b),
        }


class Arm(Inputs):
    assigned: Population
    successes: Count
    missing_outcomes: Count
    guardrail_events: Count = Field(
        description="Complete adverse event count across all assigned units."
    )

    @model_validator(mode="after")
    def valid_counts(self):
        if self.successes + self.missing_outcomes > self.assigned:
            raise ValueError("Impossible outcome counts")
        return self


class Experiment(Inputs):
    """Evaluate a predeclared lift rule and adverse-event limit per assigned unit. Logical bounds only, no significance or causality claim. Require complete guardrails and equal follow-up."""

    control: Arm
    treatment: Arm
    minimum_lift_points: Points
    max_extra_events_per_1000: Annotated[Decimal, Field(ge=0, le=10**12)]

    def run(self):
        c, t = self.control, self.treatment
        low = 100 * (
            Fraction(t.successes, t.assigned)
            - Fraction(c.successes + c.missing_outcomes, c.assigned)
        )
        high = 100 * (
            Fraction(t.successes + t.missing_outcomes, t.assigned)
            - Fraction(c.successes, c.assigned)
        )
        extra = 1000 * (
            Fraction(t.guardrail_events, t.assigned) - Fraction(c.guardrail_events, c.assigned)
        )
        safe = extra <= self.max_extra_events_per_1000
        metric = (
            "pass"
            if low >= self.minimum_lift_points
            else "fail"
            if high < self.minimum_lift_points
            else "inconclusive"
        )
        return {
            "lift_bounds_points": [round(float(v), 8) for v in (low, high)],
            "extra_events_per_1000": round(float(extra), 8),
            "guardrail_pass": safe,
            "metric": metric,
            "rule_pass": safe and metric == "pass",
        }


class Unseen(Inputs):
    """Estimate how many concerns separate reviewers have not named. Count all AI passes together as one source. Count only concerns in areas every source examined. Usually runs low and says nothing about severity."""

    separate_sources: Tally = Field(
        description="Sources that wrote lists without seeing the others. All AI passes are one source."
    )
    people: Tally = Field(description="How many of those sources are people.")
    named_once: Tally = Field(description="Concerns named by exactly one source.")
    named_twice: Tally = Field(description="Concerns named by exactly two sources.")
    named_more: Tally = Field(description="Concerns named by three or more sources.")
    same_ground: StrictBool = Field(
        description="True only if every counted source examined every counted area."
    )

    @model_validator(mode="after")
    def valid_counts(self):
        if (
            self.people > self.separate_sources
            or (self.named_twice and self.separate_sources < 2)
            or (self.named_more and self.separate_sources < 3)
            or (self.named_once and not self.separate_sources)
        ):
            raise ValueError("Impossible source counts")
        return self

    def run(self):
        observed = self.named_once + self.named_twice + self.named_more
        reason = ""
        if not self.same_ground:
            reason = "Sources examined different areas, so little overlap was expected."
        elif self.separate_sources < 3:
            reason = "Needs three separate sources across the shared scope."
        elif self.people < 2:
            reason = "Needs at least two people among the separate sources."
        elif not observed:
            reason = "No concerns were counted in the shared scope."

        def floor(once, twice):
            m = self.separate_sources
            return round(float(Fraction((m - 1) * once * (once - 1), 2 * m * (twice + 1))), 8)

        once, twice = self.named_once, self.named_twice
        return {
            "observed": observed,
            "estimated_unnamed": None if reason else floor(once, twice),
            "if_one_pair_is_the_same": floor(once - 2, twice + 1)
            if not reason and once >= 2
            else None,
            "reason": reason,
        }


class Forecast(Inputs):
    chance: Annotated[int, Field(strict=True, ge=1, le=99)] = Field(
        description="Stated percent chance that the claim turns out true."
    )
    happened: StrictBool


class Score(Inputs):
    """Score settled yes or no forecasts with the Brier score. Leave out open and void forecasts. Refuses chances recalled after the outcome."""

    forecasts: list[Forecast] = Field(min_length=1, max_length=500)
    recorded_before_outcome: StrictBool = Field(
        description="True only if every chance was written down before its outcome was known."
    )

    def run(self):
        if not self.recorded_before_outcome:
            raise ValueError("Only chances recorded before the outcome can be scored.")
        n = len(self.forecasts)
        misses = sum(f.chance != 50 and (f.chance > 50) != f.happened for f in self.forecasts)
        squares = sum((f.chance - 100 * f.happened) ** 2 for f in self.forecasts)
        return {
            "settled": n,
            "happened": sum(f.happened for f in self.forecasts),
            "expected": sum(f.chance for f in self.forecasts) / 100,
            "brier_score": round(squares / n / 10000, 8),
            "always_fifty_scores": 0.25,
            "misses_on_the_likelier_side": misses,
            "enough_to_judge_calibration": n >= 20,
        }


PUBLIC = {
    "calculate_break_even": BreakEven,
    "compare_scenarios": Compare,
    "analyze_sensitivity": Sensitivity,
    "calculate_cannibalization": Pricing,
    "bound_overlap": Overlap,
    "evaluate_experiment": Experiment,
    "estimate_unseen": Unseen,
    "score_forecasts": Score,
}
