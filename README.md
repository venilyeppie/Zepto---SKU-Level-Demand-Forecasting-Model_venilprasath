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

```text
category        rank_in_category sku_id sku_name              forecast_units_4w forecast_value_inr category_value_inr share_pct
Beverages                      1 SKU025 Rose Sharbat 750ml               3881.6         1009204.85         3307173.49     30.52
Beverages                      2 SKU024 Coconut Water 200ml              2607.2          860388.74         3307173.49     26.02
Beverages                      3 SKU022 Filter Coffee 250g               4907.6          760680.77         3307173.49     23.00
Diyas & Decor                  1 SKU012 Rangoli Colour Set               2230.6         1070670.31         2884140.83     37.12
Diyas & Decor                  2 SKU011 Clay Diya Pack of 12             1641.5          878182.87         2884140.83     30.45
Diyas & Decor                  3 SKU015 Torana Door Hanging              1617.2          363876.34         2884140.83     12.62
Dry Fruits                     1 SKU006 Almonds 500g                     1811.9         1938768.07         7915191.37     24.49
Dry Fruits                     2 SKU007 Cashews 500g                     1830.2         1894293.36         7915191.37     23.93
Dry Fruits                     3 SKU008 Raisins 500g                     1749.1         1609152.36         7915191.37     20.33
Snacks                         1 SKU016 Namkeen Mix 400g                 6054.0         1119986.19         3056078.65     36.65
Snacks                         2 SKU020 Masala Peanuts 200g              3286.6          591581.14         3056078.65     19.36
Snacks                         3 SKU018 Chakli 250g                      4530.7          475725.03         3056078.65     15.57
Staples                        1 SKU029 Sugar 1kg                        5475.4         3449487.31        12136581.12     28.42
Staples                        2 SKU026 Sunflower Oil 1L                 3447.4         2982037.91        12136581.12     24.57
Staples                        3 SKU030 Ghee 500ml                       4818.3         2794611.32        12136581.12     23.03
Sweets                         1 SKU005 Rasgulla Tin 1kg                 2344.6         1582578.83         5671597.85     27.90
Sweets                         2 SKU004 Motichoor Ladoo 500g             2830.3         1273620.09         5671597.85     22.46
Sweets                         3 SKU002 Soan Papdi 500g                  1520.1         1254076.05         5671597.85     22.11
```


## E2. Model card

- **Target & horizon:** Weekly SKU demand (`forecast_units` and `value_inr`) for weeks 145–148 across the 30-SKU cluster (`outputs/forecast_next4w.csv`); cold-start SKUs (`SKU031`, `SKU032`, `SKU033`) are reported separately in `outputs/forecast_cold_start.csv` (3,370,340.0 INR total, not summed into the cluster).
- **Data & period:** Cleaned daily sales (`clean_daily_sales.csv`), weekly demand (`data/weekly_demand.csv`), `data/sku_master.csv`, and calendar flags through week 144 (raw daily table contained 30,374 rows with 242 NULL `units_sold` values and 0 negative rows).
- **Method:**
  1. Aggregate cleaned sales to `weekly_demand` and normalize `sku_id` joins.
  2. Exclude cold-start SKUs (`launch_date` 2025-09-08) from the main cluster under R2.
  3. Compute non-festive baseline demand (`is_festive_week = 0`, float division safe).
  4. Apply festival uplift multipliers from `calendar` (verified against week 96 Diwali vs. week 95 run-up).
  5. Generate 4-week forecasts and ±20% error bands (`lower_units`, `upper_units`).
- **Accuracy bounds:** Rolling backtest (C1, origins 94, 113, 134; horizon 4) achieved 8.81% MAPE with uplift vs. 16.22% without uplift (-7.41 pp delta, C2). For the 4-week cluster forecast (87,707.23 units; 34,970,763.31 INR), the C3 unit band is 70,224.76 to 108,558.26 units.
- **Drift risks & re-fit triggers:**


## Model card

- **Target & horizon:** 4-week SKU demand (`forecast_units`, `value_inr`) for weeks 145–148 across 30 regular SKUs (`outputs/forecast_next4w.csv`); cold-start SKUs (`SKU031`–`SKU033`) are separate in `outputs/forecast_cold_start.csv` (3,370,340.0 INR).
- **Data & period:** `clean_daily_sales.csv`, `data/weekly_demand.csv`, `data/sku_master.csv`, and calendar flags through week 144 (30,374 raw rows; 242 nulls; 0 negatives).
- **Method:**
  1. Aggregate cleaned daily sales to weekly demand.
  2. Exclude cold-start SKUs (`launch_date` 2025-09-08).
  3. Compute non-festive baseline (`is_festive_week = 0`).
  4. Apply festival uplift multipliers from `calendar`.
  5. Forecast 4 weeks with ±20% error bands (`lower_units`, `upper_units`).
- **Accuracy bounds:** Backtest (origins 94, 113, 134) gave 8.81% MAPE with uplift vs. 16.22% without (-7.41 pp delta, C2). Next 4-week cluster band (C3) is 70,224.76–108,558.26 units (point: 87,707.23 units; 34,970,763.31 INR).
- **Drift risks & re-fit triggers:**
  - *APE drift:* 4-week rolling APE > 1.5× backtest average (8.81%).
  - *Price drift:* Category median `price_inr` shifts > 15%.
  - *Assortment drift:* Unmapped/new SKUs > 5% of rows.
- **Limitations:** Synthetic data; only 2–3 past occurrences per festival; cold-start INR uses category-median `price_inr` proxies.
  - *Demand/APE drift:* Watch 4-week rolling APE; re-fit if > 1.5× backtest average APE (8.81%).
  - *Price/mix drift:* Watch category median `price_inr` vs. `sku_master`; re-fit if median shifts > 15%.
  - *Calendar/assortment shift:* Watch unmapped or new `sku_id` count; re-fit if > 5% of rows lack history.
- **Limitations:** Underlying data is synthetic; each festival has only two or three past occurrences; cold-start INR relies on category-median `price_inr` proxies rather than SKU-level catalog prices.
