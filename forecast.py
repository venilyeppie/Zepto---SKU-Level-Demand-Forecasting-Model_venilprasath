"""Festive-uplift demand forecasting functions for Part B (R2, R4, R5)."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _load_inputs(
    weekly_path: str = "data/weekly_demand.csv",
    sku_master_path: str = "data/sku_master.csv",
    calendar_path: str = "data/calendar.csv",
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Load weekly demand, SKU master, and calendar tables."""
    weekly = pd.read_csv(weekly_path)
    sku_master = pd.read_csv(sku_master_path)
    calendar = pd.read_csv(calendar_path)

    weekly["sku_id"] = weekly["sku_id"].astype(str).str.strip().str.upper()
    sku_master["sku_id"] = sku_master["sku_id"].astype(str).str.strip().str.upper()
    weekly["festival_label"] = weekly["festival_label"].fillna("")
    calendar["festival_label"] = calendar["festival_label"].fillna("")
    return weekly, sku_master, calendar


def baseline(
    weekly_df: pd.DataFrame,
    sku_id: str,
    week_no: int,
    min_non_festive_weeks: int = 4,
) -> float | None:
    """R2 Baseline for a SKU at week_no using non-festive weeks in [week_no-12, week_no-1].

    Returns None if the SKU has fewer than `min_non_festive_weeks` non-festive
    weeks in that lookback window (cold-start / unqualified).
    """
    sku_clean = str(sku_id).strip().upper()
    window = weekly_df[
        (weekly_df["sku_id"] == sku_clean)
        & (weekly_df["week_no"] >= week_no - 12)
        & (weekly_df["week_no"] <= week_no - 1)
        & (weekly_df["is_festive_week"] == 0)
    ]
    non_blank = window["weekly_units"].dropna()
    if len(non_blank) < min_non_festive_weeks:
        return None
    return float(non_blank.mean())


def festive_multipliers(
    origin: int,
    weekly_df: pd.DataFrame | None = None,
    sku_master_df: pd.DataFrame | None = None,
) -> pd.DataFrame:
    """R3 & R4 Festive multipliers up to `origin` (no data after `origin`).

    For each qualifying SKU and festive week W <= origin, computes
    ratio = weekly_units[W] / baseline(sku_id, W). Averages ratios by
    (category, festival_label).
    """
    if weekly_df is None or sku_master_df is None:
        weekly_df, sku_master_df, _ = _load_inputs()

    hist = weekly_df[weekly_df["week_no"] <= origin].copy()
    hist = hist.merge(
        sku_master_df[["sku_id", "category"]].drop_duplicates(),
        on="sku_id",
        how="left",
    )

    festive_rows = hist[
        (hist["is_festive_week"] == 1)
        & (hist["festival_label"].notna())
        & (hist["festival_label"] != "")
        & (hist["weekly_units"].notna())
    ].copy()

    ratios = []
    for row in festive_rows.itertuples(index=False):
        base = baseline(hist, row.sku_id, int(row.week_no))
        if base is not None and base > 0:
            ratios.append(
                {
                    "category": row.category,
                    "festival_label": row.festival_label,
                    "sku_id": row.sku_id,
                    "week_no": int(row.week_no),
                    "ratio": float(row.weekly_units) / base,
                }
            )

    if not ratios:
        return pd.DataFrame(
            columns=["category", "festival_label", "multiplier", "n_obs"]
        )

    ratio_df = pd.DataFrame(ratios)
    mult_df = (
        ratio_df.groupby(["category", "festival_label"], as_index=False)
        .agg(multiplier=("ratio", "mean"), n_obs=("ratio", "count"))
        .sort_values(["category", "festival_label"])
        .reset_index(drop=True)
    )
    return mult_df


def make_forecast(
    origin: int,
    horizon: int = 4,
    weekly_path: str = "data/weekly_demand.csv",
    sku_master_path: str = "data/sku_master.csv",
    calendar_path: str = "data/calendar.csv",
) -> pd.DataFrame:
    """R5 Four-week forecast from `origin` (weeks origin+1 .. origin+horizon).

    Uses only weeks <= origin. Returns columns:
    sku_id, week_no, week_start, festival_label, baseline_units,
    multiplier, forecast_units, price_inr, value_inr.
    """
    weekly_df, sku_master_df, calendar_df = _load_inputs(
        weekly_path, sku_master_path, calendar_path
    )
    hist = weekly_df[weekly_df["week_no"] <= origin].copy()

    sku_meta = sku_master_df[["sku_id", "category"]].drop_duplicates()
    price_map = (
        hist.sort_values("week_no")
        .groupby("sku_id", as_index=False)["price_inr"]
        .last()
        .merge(sku_meta, on="sku_id", how="left")
    )

    mult_df = festive_multipliers(origin, hist, sku_master_df)
    mult_lookup = {
        (r.category, r.festival_label): float(r.multiplier)
        for r in mult_df.itertuples(index=False)
    }

    target_weeks = list(range(origin + 1, origin + horizon + 1))
    cal_weeks = (
        calendar_df[calendar_df["week_no"].isin(target_weeks)][
            ["week_no", "week_start", "festival_label"]
        ]
        .drop_duplicates(subset=["week_no"])
        .sort_values("week_no")
    )

    rows = []
    for sku in price_map.itertuples(index=False):
        # R5 uses baseline for week origin + 1 across horizon weeks
        base_units = baseline(hist, sku.sku_id, origin + 1)
        if base_units is None:
            continue  # Exclude cold-start / unqualified SKUs from Part B

        for wk in cal_weeks.itertuples(index=False):
            fest_label = wk.festival_label if pd.notna(wk.festival_label) else ""
            if fest_label:
                mult = mult_lookup.get((sku.category, fest_label), 1.0)
            else:
                mult = 1.0

            forecast_units = base_units * mult
            price_inr = float(sku.price_inr)
            value_inr = forecast_units * price_inr

            rows.append(
                {
                    "sku_id": sku.sku_id,
                    "week_no": int(wk.week_no),
                    "week_start": wk.week_start,
                    "festival_label": fest_label,
                    "baseline_units": base_units,
                    "multiplier": mult,
                    "forecast_units": forecast_units,
                    "price_inr": price_inr,
                    "value_inr": value_inr,
                }
            )

    cols = [
        "sku_id",
        "week_no",
        "week_start",
        "festival_label",
        "baseline_units",
        "multiplier",
        "forecast_units",
        "price_inr",
        "value_inr",
    ]
    return pd.DataFrame(rows, columns=cols)


if __name__ == "__main__":
    fc = make_forecast(origin=144)
    print("Forecast shape:", fc.shape)
    print("Qualifying SKUs forecasted:", fc["sku_id"].nunique())
    print(fc.head(12).to_string(index=False))
