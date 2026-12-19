## A3. Data-Quality Log

| Rule | What Was Done | Rows / Values Affected | Proof Check |
| :--- | :--- | :--- | :--- |
| **Rule 1** | Dropped exact duplicate rows | 50 rows removed (30,374 → 30,324) | `len(df) == 30324` |
| **Rule 2** | Trimmed spaces and uppercased `sku_id` | 63 messy IDs fixed (96 → 33 distinct SKUs) | `df["sku_id"].nunique() == 33` |
| **Rule 3** | Converted `selling_price` text to integer `price_inr` | All 30,324 rows converted | `price_inr` is integer; no blanks |
| **Rule 4** | Set `units_sold > 1,000` to blank (`NaN`) | 12 outlier values blanked | `df["units_sold"].max() <= 1000` |
| **Rule 5** | Kept all blank `units_sold` as blank (no `0` fill) | 254 total blanks kept (242 original + 12 from Rule 4) | `clean_df["units_sold"].isna().sum() == 254` |

### Blank `units_sold` Questions
* **Do I need this column?** Yes. It is used to calculate weekly demand, baselines, festive multipliers, and the final forecast.
* **What does a blank mean?** Missing or invalid data (unrecorded sales or entry errors over 1,000), not zero sales.
* **Would filling it invent information?** Yes. Filling with `0` would make real sales look lower and reduce the forecast. Leaving it blank lets `AVG()` ignore missing days honestly.

### Output Check
* **`data/clean_daily_sales.csv`:** 30,324 rows, 33 SKUs, 254 blank `units_sold` values.
* **`data/weekly_demand.csv`:** 4,332 rows; the 3 new SKUs (`SKU031`–`SKU033`) have 4 weeks each.


### B3 — Top 3 SKUs per Category by 4-Week Forecast INR Value

| category | rank_in_category | sku_id | sku_name | forecast_units_4w | forecast_value_inr | category_value_inr | share_pct |
| :--- | :---: | :--- | :--- | ---: | ---: | ---: | ---: |
| ... | 1 | ... | ... | ... | INR ... | INR ... | ... |

