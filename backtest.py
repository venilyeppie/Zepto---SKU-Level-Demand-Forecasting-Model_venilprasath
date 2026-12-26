"""Backtest Part B forecasts at origins 94, 113, and 134 (Task C1)."""

from __future__ import annotations

import os
import numpy as np
import pandas as pd

import forecast


ORIGINS = [94, 113, 134]


def ape(actual, forecast):
    """Absolute percentage error, in percent."""
    return abs(actual - forecast) / actual * 100


def run_backtest(
    origins: list[int] = ORIGINS,
    horizon: int = 4,
    weekly_path: str = "data/weekly_demand.csv",
    sku_master_path: str = "data/sku_master.csv",
    calendar_path: str = "data/calendar.csv",
    out_path: str = "outputs/backtest.csv",
) -> pd.DataFrame:
    """Run make_forecast at each origin, attach actuals and no-uplift APE, and save CSV."""
    weekly_df = pd.read_csv(weekly_path)
    weekly_df["sku_id"] = weekly_df["sku_id"].astype(str).str.strip().str.upper()

    actual_lookup = weekly_df.set_index(["sku_id", "week_no"])["weekly_units"]

    frames = []
    for origin in origins:
        fc = forecast.make_forecast(
            origin=origin,
            horizon=horizon,
            weekly_path=weekly_path,
            sku_master_path=sku_master_path,
            calendar_path=calendar_path,
        ).copy()

        fc["origin"] = origin
        fc["actual_units"] = [
            actual_lookup.get((sku, wk), np.nan)
            for sku, wk in zip(fc["sku_id"], fc["week_no"])
        ]
        fc["no_uplift_units"] = fc["baseline_units"]

        fc["ape_uplift"] = [
            ape(act, pred) if pd.notna(act) and act != 0 else np.nan
            for act, pred in zip(fc["actual_units"], fc["forecast_units"])
        ]
        fc["ape_no_uplift"] = [
            ape(act, pred) if pd.notna(act) and act != 0 else np.nan
            for act, pred in zip(fc["actual_units"], fc["no_uplift_units"])
        ]

        frames.append(fc)

    bt = pd.concat(frames, ignore_index=True)

    ordered_cols = [
        "origin",
        "sku_id",
        "week_no",
        "week_start",
        "festival_label",
        "baseline_units",
        "multiplier",
        "forecast_units",
        "no_uplift_units",
        "actual_units",
        "price_inr",
        "value_inr",
        "ape_uplift",
        "ape_no_uplift",
    ]
    bt = bt[ordered_cols]

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    bt.to_csv(out_path, index=False)
    return bt


if __name__ == "__main__":
    bt_df = run_backtest()
    print("Saved outputs/backtest.csv | shape:", bt_df.shape)
    print("Origins:", sorted(bt_df["origin"].unique()))
    print("Null actual_units:", int(bt_df["actual_units"].isna().sum()))
    print(
        bt_df.groupby("origin")[["ape_uplift", "ape_no_uplift"]]
        .agg(["count", "mean", "median"])
        .round(2)
        .to_string()
    )
