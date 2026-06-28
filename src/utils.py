"""
VSIP Lab
utils.py

Utility functions used across the project.
"""

from __future__ import annotations

from decimal import Decimal, getcontext, ROUND_HALF_UP
from math import pow

# Use high precision for financial calculations
getcontext().prec = 28

MONEY_PLACES = Decimal("0.01")
ZERO = Decimal("0")


# ---------------------------------------------------------
# Decimal Helpers
# ---------------------------------------------------------

def to_decimal(value) -> Decimal:
    """
    Safely convert value to Decimal.
    """
    if isinstance(value, Decimal):
        return value

    return Decimal(str(value))


def money(value: Decimal) -> Decimal:
    """
    Round to currency precision.
    """
    return value.quantize(
        MONEY_PLACES,
        rounding=ROUND_HALF_UP,
    )


# ---------------------------------------------------------
# CAGR Helpers
# ---------------------------------------------------------

def weekly_growth_factor(
    annual_cagr: Decimal,
    periods_per_year: int = 52,
) -> Decimal:
    """
    Convert annual CAGR to an effective weekly growth factor.

    Example

    18%

    becomes

    1.003189...
    """

    annual_rate = float(annual_cagr) / 100.0

    growth = pow(
        1.0 + annual_rate,
        1.0 / periods_per_year,
    )

    return Decimal(str(growth))


def periodic_growth_rate(
    annual_cagr: Decimal,
    periods_per_year: int = 52,
) -> Decimal:
    """
    Returns only the periodic growth rate.

    Example

    18%

    →

    0.003189...
    """

    return (
        weekly_growth_factor(
            annual_cagr,
            periods_per_year,
        )
        - Decimal("1")
    )


# ---------------------------------------------------------
# Financial Helpers
# ---------------------------------------------------------

def future_value(
    amount: Decimal,
    annual_cagr: Decimal,
    periods: int,
    periods_per_year: int = 52,
) -> Decimal:
    """
    Future value of a single investment.
    """

    factor = weekly_growth_factor(
        annual_cagr,
        periods_per_year,
    )

    return amount * (factor ** periods)


def percentage(
    numerator: Decimal,
    denominator: Decimal,
) -> Decimal:

    if denominator == ZERO:
        return ZERO

    return (
        numerator
        / denominator
        * Decimal("100")
    )


# ---------------------------------------------------------
# Formatting
# ---------------------------------------------------------

def format_currency(
    value: Decimal,
) -> str:

    return f"₹{money(value):,.2f}"


def format_percentage(
    value: Decimal,
) -> str:

    return f"{money(value)}%"


# ---------------------------------------------------------
# Validation
# ---------------------------------------------------------

def validate_positive(
    value: Decimal,
    field_name: str,
):

    if value < ZERO:
        raise ValueError(
            f"{field_name} cannot be negative."
        )