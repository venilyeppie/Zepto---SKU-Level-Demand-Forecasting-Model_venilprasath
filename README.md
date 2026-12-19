
# Zepto — SKU-Level Demand Forecasting Model

## A3. Data-Quality Log

**Rule 1 – Removed exact duplicate rows**
- 50 rows removed (30,374 → 30,324).

**Rule 2 – Cleaned SKU IDs**
- Trimmed spaces and converted `sku_id` to uppercase.
- 63 messy IDs fixed (96 → 33 distinct SKUs).

**Rule 3 – Converted selling price**
- Converted `selling_price` text to integer `price_inr`.

**Rule 4 – Handled outliers**
- Set `units_sold > 1,000` to blank (`NaN`).
- 12 outlier values blanked.

**Rule 5 – Preserved missing values**
- Kept all blank `units_sold` as blank (no `0` fill).
- 254 total blanks kept (242 original + 12 from Rule 4).

---

## Blank `units_sold` – Explanation

**Do I need this column?**

Yes. It is used to calculate weekly demand, baselines, festive multipliers, and the final forecast.

**What does a blank mean?**

Missing or invalid data (unrecorded sales or entry errors over 1,000), not zero sales.

**Would filling it invent information?**

Yes. Filling with `0` would make real sales look lower and reduce the forecast.

Leaving it blank lets `AVG()` ignore missing days honestly.

