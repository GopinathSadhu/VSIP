"""
VSIP Lab
models.py

Core domain models.

This module contains ONLY data models.
No business logic should be implemented here.

Author: VSIP Lab
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal
from enum import Enum
from typing import List, Optional


# ==========================================================
# Transaction Types
# ==========================================================

class TransactionType(Enum):
    INITIAL = "INITIAL"
    SIP = "SIP"
    EXTRA_BUY = "EXTRA_BUY"
    WITHDRAWAL = "WITHDRAWAL"


# ==========================================================
# Historical Price Point
# ==========================================================

@dataclass(slots=True, frozen=True)
class PricePoint:
    """
    Represents one weekly NAV/Index value.
    """

    date: datetime

    nav: Decimal


# ==========================================================
# Purchase Lot
# ==========================================================

@dataclass(slots=True)
class PurchaseLot:
    """
    Represents one purchase transaction.

    Used for FIFO taxation.
    """

    purchase_date: datetime

    units: Decimal

    nav: Decimal

    @property
    def invested_amount(self) -> Decimal:

        return self.units * self.nav


# ==========================================================
# Transaction
# ==========================================================

@dataclass(slots=True)
class Transaction:

    date: datetime

    transaction_type: TransactionType

    amount: Decimal

    nav: Decimal

    units: Decimal

    remarks: str = ""


# ==========================================================
# Weekly Portfolio Snapshot
# ==========================================================

@dataclass(slots=True)
class PortfolioSnapshot:

    date: datetime

    nav: Decimal

    target_value: Decimal

    portfolio_value: Decimal

    units: Decimal

    weekly_sip: Decimal

    extra_investment: Decimal

    withdrawal: Decimal

    cumulative_investment: Decimal

    cumulative_withdrawal: Decimal

    net_investment: Decimal

    realized_gain: Decimal

    unrealized_gain: Decimal

    cash_flow: Decimal


# ==========================================================
# Simulation Result
# ==========================================================

@dataclass
class SimulationResult:

    snapshots: List[PortfolioSnapshot] = field(default_factory=list)

    transactions: List[Transaction] = field(default_factory=list)


# ==========================================================
# Simulation Statistics
# ==========================================================

@dataclass
class SimulationStatistics:

    simulation_start: Optional[datetime] = None

    simulation_end: Optional[datetime] = None

    total_weeks: int = 0

    initial_investment: Decimal = Decimal("0")

    weekly_sip: Decimal = Decimal("0")

    target_cagr: Decimal = Decimal("0")

    final_portfolio: Decimal = Decimal("0")

    final_units: Decimal = Decimal("0")

    final_nav: Decimal = Decimal("0")

    total_sip: Decimal = Decimal("0")

    total_extra_investment: Decimal = Decimal("0")

    total_withdrawal: Decimal = Decimal("0")

    total_investment: Decimal = Decimal("0")

    net_investment: Decimal = Decimal("0")

    realized_gain: Decimal = Decimal("0")

    unrealized_gain: Decimal = Decimal("0")

    profit: Decimal = Decimal("0")

    roi: Decimal = Decimal("0")

    xirr: Optional[Decimal] = None

    max_extra_investment: Decimal = Decimal("0")

    max_withdrawal: Decimal = Decimal("0")

    buy_weeks: int = 0

    withdrawal_weeks: int = 0

    longest_buy_streak: int = 0

    longest_withdrawal_streak: int = 0

    recommended_liquidity: Decimal = Decimal("0")