"""
VSIP Lab
target.py

Target portfolio path generator.

The simulator should never know how the target
portfolio value is calculated.

Author: VSIP Lab
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, getcontext

getcontext().prec = 28


@dataclass(slots=True)
class TargetState:
    week: int
    target_value: Decimal


class FixedCAGRTarget:

    """
    Target portfolio based on a fixed annual CAGR.

    Assumption:
        Weekly SIP happens at END of week.

    Formula

        Target(n)

        =

        Target(n-1) * growth

        +

        Weekly SIP
    """

    def __init__(
        self,
        initial_investment: Decimal,
        weekly_sip: Decimal,
        annual_cagr: Decimal,
        periods_per_year: int = 52,
    ):

        if initial_investment < 0:
            raise ValueError("Initial investment cannot be negative")

        if weekly_sip < 0:
            raise ValueError("Weekly SIP cannot be negative")

        if annual_cagr < 0:
            raise ValueError("Annual CAGR cannot be negative")

        self.initial = initial_investment

        self.weekly_sip = weekly_sip

        self.annual_cagr = annual_cagr

        self.periods = periods_per_year

        self.week = 0

        self.current_target = initial_investment

        self.weekly_growth = (
            Decimal("1")
            + (
                annual_cagr
                / Decimal("100")
                / Decimal(periods_per_year)
            )
        )

    @property
    def value(self) -> Decimal:
        return self.current_target

    def current(self) -> TargetState:

        return TargetState(

            week=self.week,

            target_value=self.current_target,

        )

    def advance(self) -> TargetState:

        self.week += 1

        #
        # Existing money compounds first.
        #

        self.current_target *= self.weekly_growth

        #
        # Weekly SIP added afterwards.
        #

        self.current_target += self.weekly_sip

        return self.current()

    def reset(self):

        self.week = 0

        self.current_target = self.initial

    def generate(self, weeks: int):

        """
        Generate complete target path.

        Useful for charts.
        """

        self.reset()

        targets = [self.current()]

        for _ in range(weeks - 1):

            targets.append(self.advance())

        return targets