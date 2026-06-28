"""
VSIP Lab
loader.py

Historical data loader.

Responsibilities
----------------
* Read CSV / Excel
* Validate input schema
* Clean data
* Convert to PricePoint objects
"""

from __future__ import annotations

from pathlib import Path
from typing import List

import pandas as pd

from .config import config
from .models import PricePoint
from .utils import to_decimal


class HistoricalDataLoader:

    def __init__(
        self,
        filename: str | Path | None = None,
    ):

        if filename is None:
            filename = (
                config.data.input_folder /
                config.data.historical_file
            )

        self.filename = Path(filename)

    # ---------------------------------------------------------

    def load(self) -> List[PricePoint]:

        df = self._read()

        df = self._validate(df)

        df = self._clean(df)

        return self._to_price_points(df)

    # ---------------------------------------------------------

    def _read(self) -> pd.DataFrame:

        if not self.filename.exists():
            raise FileNotFoundError(self.filename)

        suffix = self.filename.suffix.lower()

        if suffix == ".csv":
            return pd.read_csv(self.filename)

        if suffix in (".xlsx", ".xls"):

            return pd.read_excel(
                self.filename,
                sheet_name=config.data.sheet_name,
            )

        raise ValueError(
            f"Unsupported file format : {suffix}"
        )

    # ---------------------------------------------------------

    def _validate(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        required = [
            config.data.date_column,
            config.data.price_column,
        ]

        missing = [
            col
            for col in required
            if col not in df.columns
        ]

        if missing:

            raise ValueError(
                f"Missing columns : {missing}"
            )

        return df

    # ---------------------------------------------------------

    def _clean(
        self,
        df: pd.DataFrame,
    ) -> pd.DataFrame:

        date_col = config.data.date_column
        price_col = config.data.price_column

        df = df.copy()

        #
        # Remove empty rows
        #

        df = df.dropna(
            subset=[
                date_col,
                price_col,
            ]
        )

        #
        # Parse date
        #

        df[date_col] = pd.to_datetime(
            df[date_col]
        )

        #
        # Parse price
        #

        df[price_col] = (
            df[price_col]
            .astype(str)
            .str.replace(",", "", regex=False)
            .astype(float)
        )

        #
        # Sort
        #

        df = df.sort_values(
            by=date_col
        )

        #
        # Remove duplicate dates
        #

        duplicates = df.duplicated(
            subset=date_col
        )

        if duplicates.any():

            raise ValueError(
                "Duplicate dates found."
            )

        df = df.reset_index(
            drop=True
        )

        return df

    # ---------------------------------------------------------

    def _to_price_points(
        self,
        df: pd.DataFrame,
    ) -> List[PricePoint]:

        date_col = config.data.date_column
        price_col = config.data.price_column

        history = []

        for row in df.itertuples(index=False):

            history.append(

                PricePoint(

                    date=getattr(
                        row,
                        date_col,
                    ),

                    nav=to_decimal(

                        getattr(
                            row,
                            price_col,
                        )

                    ),

                )

            )

        return history

    # ---------------------------------------------------------

    def summary(self):

        history = self.load()

        print()

        print("=" * 60)

        print("Historical Data Summary")

        print("=" * 60)

        print("Records :", len(history))

        print("Start   :", history[0].date)

        print("End     :", history[-1].date)

        print("First NAV :", history[0].nav)

        print("Last NAV  :", history[-1].nav)

        print("=" * 60)