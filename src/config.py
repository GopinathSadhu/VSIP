"""
VSIP Lab
config.py

Global configuration for the simulator.
"""

from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path


# ---------------------------------------------------------------------
# Simulation Configuration
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class SimulationConfig:

    # Initial amount invested
    initial_investment: Decimal = Decimal("100000")

    # Weekly SIP
    weekly_sip: Decimal = Decimal("2500")

    # Annual Target CAGR
    target_cagr: Decimal = Decimal("18")

    # Compounding periods
    periods_per_year: int = 52

    # Currency precision
    decimal_places: int = 2


# ---------------------------------------------------------------------
# Input Data Configuration
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class DataConfig:

    input_folder: Path = Path("data")

    output_folder: Path = Path("output")

    historical_file: str = "Nifty_Alpha_50.xlsx"

    sheet_name: str = "Weekly"

    date_column: str = "Date"

    price_column: str = "Price"


# ---------------------------------------------------------------------
# Report Configuration
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class ReportConfig:

    excel_filename: str = "VSIP_Report.xlsx"

    chart_folder: str = "charts"

    generate_charts: bool = True

    generate_excel: bool = True


# ---------------------------------------------------------------------
# Main Application Config
# ---------------------------------------------------------------------

@dataclass(frozen=True)
class Config:

    simulation = SimulationConfig()

    data = DataConfig()

    report = ReportConfig()


config = Config()