"""
VSIP Lab
strategy.py

Investment strategy implementations.

The simulator knows NOTHING about VSIP.
It simply asks the strategy for an action.

Author: VSIP Lab
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


ZERO = Decimal("0")


# ==========================================================
# Strategy Action Types
# ==========================================================

class StrategyActionType(Enum):

    NONE = "NONE"

    BUY = "BUY"

    SELL = "SELL"


# ==========================================================
# Strategy Decision
# ==========================================================

@dataclass(slots=True)
class StrategyDecision:

    action: StrategyActionType

    amount: Decimal

    reason: str = ""


# ==========================================================
# Base Strategy
# ==========================================================

class Strategy(ABC):
    """
    Base class for every investment strategy.
    """

    @abstractmethod
    def evaluate(
        self,
        portfolio_value: Decimal,
        target_value: Decimal,
    ) -> StrategyDecision:
        """
        Decide what action should be taken.

        Returns
        -------
        StrategyDecision
        """
        pass


# ==========================================================
# VSIP Strategy
# ==========================================================

class VSIPStrategy(Strategy):

    """
    Exact VSIP implementation.

    Rules

        Portfolio < Target

            Buy exactly enough.

        Portfolio > Target

            Withdraw exactly the excess.

    """

    def evaluate(
        self,
        portfolio_value: Decimal,
        target_value: Decimal,
    ) -> StrategyDecision:

        difference = target_value - portfolio_value

        #
        # Portfolio below target
        #

        if difference > ZERO:

            return StrategyDecision(

                action=StrategyActionType.BUY,

                amount=difference,

                reason="Portfolio below target",

            )

        #
        # Portfolio above target
        #

        if difference < ZERO:

            return StrategyDecision(

                action=StrategyActionType.SELL,

                amount=abs(difference),

                reason="Portfolio above target",

            )

        #
        # Perfect match
        #

        return StrategyDecision(

            action=StrategyActionType.NONE,

            amount=ZERO,

            reason="Already on target",

        )


# ==========================================================
# Traditional SIP Strategy
# ==========================================================

class SIPStrategy(Strategy):

    """
    Traditional SIP.

    Never withdraw.
    Never invest extra.

    Weekly SIP is handled by simulator.
    """

    def evaluate(
        self,
        portfolio_value: Decimal,
        target_value: Decimal,
    ) -> StrategyDecision:

        return StrategyDecision(

            action=StrategyActionType.NONE,

            amount=ZERO,

            reason="Traditional SIP",

        )


# ==========================================================
# Buy & Hold
# ==========================================================

class BuyAndHoldStrategy(Strategy):

    """
    Initial investment only.

    Never buy again.

    Never sell.
    """

    def evaluate(
        self,
        portfolio_value: Decimal,
        target_value: Decimal,
    ) -> StrategyDecision:

        return StrategyDecision(

            action=StrategyActionType.NONE,

            amount=ZERO,

            reason="Buy & Hold",

        )