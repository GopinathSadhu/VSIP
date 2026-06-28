"""
VSIP Lab
simulator.py

Simulation engine.

Responsibilities
----------------
* Drive the weekly simulation
* Coordinate Target, Strategy and Portfolio
* Create weekly snapshots
* Return SimulationResult

Contains NO reporting logic.
Contains NO Excel logic.
Contains NO chart logic.
"""

from __future__ import annotations

from decimal import Decimal
from typing import List

from .models import (
    PricePoint,
    PortfolioSnapshot,
    SimulationResult,
)

from .portfolio import Portfolio
from .strategy import (
    Strategy,
    StrategyActionType,
)
from .target import FixedCAGRTarget

ZERO = Decimal("0")


class Simulator:
    """
    Core simulation engine.
    """

    def __init__(
        self,
        strategy: Strategy,
        target: FixedCAGRTarget,
        portfolio: Portfolio,
    ):

        self.strategy = strategy
        self.target = target
        self.portfolio = portfolio

    # -------------------------------------------------------
    # Public API
    # -------------------------------------------------------

    def run(
        self,
        history: List[PricePoint],
    ) -> SimulationResult:

        if not history:
            raise ValueError("Historical data is empty.")

        result = SimulationResult()

        self._initialize(history[0])

        for week_number, point in enumerate(history):

            snapshot = self._process_week(
                week_number,
                point,
            )

            result.snapshots.append(snapshot)

        result.transactions.extend(
            self.portfolio.transactions
        )

        return result

    # -------------------------------------------------------
    # Initialization
    # -------------------------------------------------------

    def _initialize(
        self,
        first_price: PricePoint,
    ):

        """
        Initial investment.
        """

        self.portfolio.buy(
            date=first_price.date,
            amount=self.target.initial,
            nav=first_price.nav,
            transaction_type=None,   # updated later
        )

    # -------------------------------------------------------
    # One week processing
    # -------------------------------------------------------

    def _process_week(
        self,
        week: int,
        point: PricePoint,
    ) -> PortfolioSnapshot:

        #
        # Target progression
        #

        if week > 0:
            self.target.advance()

        #
        # Weekly SIP
        #

        if week > 0:

            self.portfolio.buy(
                date=point.date,
                amount=self.target.weekly_sip,
                nav=point.nav,
                transaction_type=None,
            )

        #
        # Current portfolio
        #

        portfolio_value = self.portfolio.value(
            point.nav
        )

        #
        # Ask strategy
        #

        decision = self.strategy.evaluate(
            portfolio_value=portfolio_value,
            target_value=self.target.value,
        )

        #
        # Execute
        #

        extra_buy = ZERO
        withdrawal = ZERO

        if decision.action == StrategyActionType.BUY:

            extra_buy = decision.amount

            self.portfolio.buy(
                point.date,
                extra_buy,
                point.nav,
                transaction_type=None,
            )

        elif decision.action == StrategyActionType.SELL:

            withdrawal = decision.amount

            self.portfolio.sell(
                point.date,
                withdrawal,
                point.nav,
            )

        #
        # Snapshot
        #

        return self._create_snapshot(
            point,
            extra_buy,
            withdrawal,
        )
        
    # -------------------------------------------------------
    # Snapshot Creation
    # -------------------------------------------------------

    def _create_snapshot(
        self,
        point: PricePoint,
        extra_buy: Decimal,
        withdrawal: Decimal,
    ) -> PortfolioSnapshot:
        """
        Capture current portfolio state.

        Every week produces exactly one immutable snapshot.
        """

        return PortfolioSnapshot(

            date=point.date,

            nav=point.nav,

            target_value=self.target.value,

            portfolio_value=self.portfolio.value(point.nav),

            units=self.portfolio.units,

            weekly_sip=self.target.weekly_sip,

            extra_investment=extra_buy,

            withdrawal=withdrawal,

            cumulative_investment=self.portfolio.invested_amount,

            cumulative_withdrawal=self.portfolio.withdrawn_amount,

            net_investment=self.portfolio.net_investment,

            realized_gain=self.portfolio.realized_gain,

            unrealized_gain=self.portfolio.unrealized_gain(
                point.nav
            ),

            cash_flow=(
                self.target.weekly_sip
                + extra_buy
                - withdrawal
            ),
        )

    # -------------------------------------------------------
    # Helper Functions
    # -------------------------------------------------------

    def portfolio_value(
        self,
        nav: Decimal,
    ) -> Decimal:

        return self.portfolio.value(nav)

    def reset(self):
        """
        Reset simulator state.

        Useful for optimizer.
        """

        self.target.reset()

        self.portfolio = Portfolio()
        
    # -------------------------------------------------------
    # Finalization
    # -------------------------------------------------------

    def _finalize(
        self,
        result: SimulationResult,
    ) -> SimulationResult:
        """
        Perform any final processing before
        returning the simulation result.
        """

        result.transactions = list(
            self.portfolio.transactions
        )

        return result


    # -------------------------------------------------------
    # Convenience Properties
    # -------------------------------------------------------

    @property
    def current_units(self):

        return self.portfolio.units


    @property
    def current_value(self):

        return self.portfolio.value(
            self.target.current().target_value
        )


    @property
    def total_investment(self):

        return self.portfolio.invested_amount


    @property
    def total_withdrawal(self):

        return self.portfolio.withdrawn_amount


    @property
    def realized_gain(self):

        return self.portfolio.realized_gain