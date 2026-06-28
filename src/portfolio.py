"""
VSIP Lab
portfolio.py

Core portfolio management engine.

This module is responsible for:
    • Buying units
    • Selling units
    • FIFO purchase lots
    • Portfolio valuation
    • Realized gain
    • Unrealized gain

Business rules only.
No Excel.
No pandas.
"""

from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import List

from .models import (
    PurchaseLot,
    Transaction,
    TransactionType,
)


ZERO = Decimal("0")


class Portfolio:

    def __init__(self):

        self._lots: List[PurchaseLot] = []

        self.transactions: List[Transaction] = []

        self.total_units = ZERO

        self.total_investment = ZERO

        self.total_withdrawal = ZERO

        self.realized_gain = ZERO

    # ------------------------------------------------------
    # Properties
    # ------------------------------------------------------

    @property
    def units(self) -> Decimal:
        return self.total_units

    @property
    def invested_amount(self) -> Decimal:
        return self.total_investment

    @property
    def withdrawn_amount(self) -> Decimal:
        return self.total_withdrawal

    @property
    def net_investment(self) -> Decimal:
        return self.total_investment - self.total_withdrawal

    # ------------------------------------------------------
    # Buy
    # ------------------------------------------------------

    def buy(
        self,
        date: datetime,
        amount: Decimal,
        nav: Decimal,
        transaction_type: TransactionType,
    ) -> Decimal:

        if amount <= ZERO:
            return ZERO

        if nav <= ZERO:
            raise ValueError("NAV must be positive")

        units = amount / nav

        self._lots.append(
            PurchaseLot(
                purchase_date=date,
                units=units,
                nav=nav,
            )
        )

        self.total_units += units

        self.total_investment += amount

        self.transactions.append(
            Transaction(
                date=date,
                transaction_type=transaction_type,
                amount=amount,
                nav=nav,
                units=units,
            )
        )

        return units

    # ------------------------------------------------------
    # Sell (FIFO)
    # ------------------------------------------------------

    def sell(
        self,
        date: datetime,
        amount: Decimal,
        nav: Decimal,
    ) -> Decimal:

        if amount <= ZERO:
            return ZERO

        if self.total_units <= ZERO:
            return ZERO

        units_to_sell = amount / nav

        if units_to_sell > self.total_units:
            units_to_sell = self.total_units
            amount = units_to_sell * nav

        sold_units = ZERO

        realized_gain = ZERO

        while units_to_sell > ZERO and self._lots:

            lot = self._lots[0]

            sell_units = min(
                lot.units,
                units_to_sell,
            )

            gain = (nav - lot.nav) * sell_units

            realized_gain += gain

            lot.units -= sell_units

            sold_units += sell_units

            units_to_sell -= sell_units

            if lot.units == ZERO:
                self._lots.pop(0)

        self.total_units -= sold_units

        self.total_withdrawal += amount

        self.realized_gain += realized_gain

        self.transactions.append(
            Transaction(
                date=date,
                transaction_type=TransactionType.WITHDRAWAL,
                amount=amount,
                nav=nav,
                units=sold_units,
            )
        )

        return sold_units

    # ------------------------------------------------------
    # Current Portfolio Value
    # ------------------------------------------------------

    def value(
        self,
        nav: Decimal,
    ) -> Decimal:

        return self.total_units * nav

    # ------------------------------------------------------
    # Unrealized Gain
    # ------------------------------------------------------

    def unrealized_gain(
        self,
        nav: Decimal,
    ) -> Decimal:

        gain = ZERO

        for lot in self._lots:

            gain += (nav - lot.nav) * lot.units

        return gain

    # ------------------------------------------------------
    # Average Purchase NAV
    # ------------------------------------------------------

    @property
    def average_buy_nav(self) -> Decimal:

        if self.total_units == ZERO:
            return ZERO

        invested = ZERO

        units = ZERO

        for lot in self._lots:

            invested += lot.units * lot.nav

            units += lot.units

        return invested / units

    # ------------------------------------------------------
    # Liquidity Required
    # ------------------------------------------------------

    @property
    def purchase_lots(self):

        return self._lots.copy()