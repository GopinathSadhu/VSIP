"""
VSIP Lab
statistics.py

Generates summary statistics from simulation results.
"""

from __future__ import annotations

from decimal import Decimal

from .models import (
    SimulationResult,
    SimulationStatistics,
)

ZERO = Decimal("0")


class StatisticsEngine:

    """
    Derives statistics from simulation snapshots.
    """

    def generate(
        self,
        result: SimulationResult,
    ) -> SimulationStatistics:

        if not result.snapshots:
            raise ValueError("Simulation contains no snapshots.")

        stats = SimulationStatistics()

        first = result.snapshots[0]
        last = result.snapshots[-1]

        stats.simulation_start = first.date
        stats.simulation_end = last.date
        stats.total_weeks = len(result.snapshots)

        stats.final_nav = last.nav
        stats.final_units = last.units
        stats.final_portfolio = last.portfolio_value

        stats.total_investment = last.cumulative_investment
        stats.total_withdrawal = last.cumulative_withdrawal
        stats.net_investment = last.net_investment

        stats.realized_gain = last.realized_gain
        stats.unrealized_gain = last.unrealized_gain

        stats.total_sip = sum(
            s.weekly_sip
            for s in result.snapshots
        )

        stats.total_extra_investment = sum(
            s.extra_investment
            for s in result.snapshots
        )

        stats.max_extra_investment = max(
            (s.extra_investment for s in result.snapshots),
            default=ZERO,
        )

        stats.max_withdrawal = max(
            (s.withdrawal for s in result.snapshots),
            default=ZERO,
        )

        stats.buy_weeks = sum(
            1
            for s in result.snapshots
            if s.extra_investment > ZERO
        )

        stats.withdrawal_weeks = sum(
            1
            for s in result.snapshots
            if s.withdrawal > ZERO
        )

        stats.profit = (
            stats.final_portfolio
            + stats.total_withdrawal
            - stats.total_investment
        )

        if stats.total_investment > ZERO:

            stats.roi = (
                stats.profit
                / stats.total_investment
            ) * Decimal("100")

        stats.longest_buy_streak = self._longest_buy_streak(result)
        stats.longest_withdrawal_streak = (
            self._longest_sell_streak(result)
        )

        stats.recommended_liquidity = (
            self._recommended_liquidity(result)
        )

        return stats

    # ------------------------------------------------------

    def _longest_buy_streak(
        self,
        result: SimulationResult,
    ) -> int:

        longest = 0
        current = 0

        for s in result.snapshots:

            if s.extra_investment > ZERO:

                current += 1

                longest = max(
                    longest,
                    current,
                )

            else:

                current = 0

        return longest

    # ------------------------------------------------------

    def _longest_sell_streak(
        self,
        result: SimulationResult,
    ) -> int:

        longest = 0
        current = 0

        for s in result.snapshots:

            if s.withdrawal > ZERO:

                current += 1

                longest = max(
                    longest,
                    current,
                )

            else:

                current = 0

        return longest

    # ------------------------------------------------------

    def _recommended_liquidity(
        self,
        result: SimulationResult,
    ) -> Decimal:

        """
        Maximum cumulative additional investment
        during a continuous investment streak.
        """

        reserve = ZERO
        running = ZERO

        for s in result.snapshots:

            if s.extra_investment > ZERO:

                running += s.extra_investment

                reserve = max(
                    reserve,
                    running,
                )

            else:

                running = ZERO

        return reserve