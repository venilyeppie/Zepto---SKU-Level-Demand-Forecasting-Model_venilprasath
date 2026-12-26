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

- **Target & horizon:** Four-week demand forecast (`forecast_units` and `value_inr`) for weeks 145–148 (`2025-10-06` to `2025-10-27`) across the 30-SKU main cluster (`outputs/forecast_next4w.csv`, 120 rows; peaking in week 147 Diwali at 29,851.68 units / ₹1,22,22,900). Cold-start SKUs (`SKU031`–`SKU033`, launched `2025-09-08`) are reported separately in `outputs/forecast_cold_start.csv` (₹40,43,766.28 total).
- **Data & period:** Synthetic daily sales (`data/raw_daily_sales.csv`: 30,374 rows, 242 NULL `units_sold`, 0 negative rows) cleaned to `data/clean_daily_sales.csv` (30,324 rows, 254 blanks preserved) and aggregated to `data/weekly_demand.csv` (4,332 rows, 33 SKUs, weeks 1–144, `2023-01-02` to `2025-10-05`), joined with `data/sku_master.csv` and `data/calendar.csv.
- **Method:**
  1. Clean daily sales: drop 50 exact duplicates, strip/uppercase `sku_id`, parse `price_inr` to integer, blank 12 entry errors (`units_sold > 1,000`), and keep other NULLs blank.
  2. Aggregate to weekly demand in SQL (`7.0 * AVG(units_sold)`, `MAX(price_inr)`).
  3. Compute each SKU's non-festive 12-week baseline (`[W-12, W-1]`, `is_festive_week = 0`, requiring ≥ 4 non-festive weeks—excluding `SKU031`–`SKU033` under R2).
  4. Estimate historical festive uplift multipliers (`actual / baseline`) per `(category, festival_label)` using only weeks ≤ `origin`.
  5. Forecast weeks `origin + 1` to `origin + 4` as `baseline × multiplier` with error bands (`lower_units`, `upper_units`), valuing cold-start SKUs via category-median `price_inr` (`Sweets`: ₹560, `Diyas & Decor`: ₹235).
- **Accuracy bounds:** Rolling backtest across origins 94, 113, and 134 (360 rows, C1) achieved **8.81%** overall MAPE with uplift vs. **16.22%** without uplift (**-7.41 pp** delta, C2; festive error dropped from 28.17% to 10.39%, non-festive stayed 7.69%). Using backtest relative error (`mu = 0.0192`, `s = 0.1115`, factors `0.8007` to `1.2377`, C3; 96.67% in-band coverage), the 4-week cluster forecast (**87,707.23 units**; **₹3,49,70,763.31**) spans **70,224.76 to 108,558.26 units**.
- **Drift risks & re-fit triggers:**
  - *Forecast error drift:* Monitor 4-week rolling APE; re-fit if > 1.5× backtest average APE (`8.81%`).
  - *Price/mix drift:* Monitor category median `price_inr` vs. `sku_master.csv`; re-fit if median shifts > 15%.
  - *Assortment/cold-start drift:* Monitor unmapped or new `sku_id` share; re-fit if > 5% of rows lack ≥ 4 non-festive weeks.
- **Limitations:** Underlying data is synthetic; each festival has only two or three past occurrences (2023–2025); cold-start INR values rely on category-median `price_inr` proxies rather than SKU-level catalog prices.
  - *Price/mix drift:* Monitor category median `price_inr` vs. `sku_master.csv`; re-fit if median shifts > 15%.
  - *Assortment/cold-start drift:* Monitor unmapped or new `sku_id` share; re-fit if > 5% of rows lack ≥ 4 non-festive weeks.


## A3. Data-Quality Log

| Rule | What Was Done | Rows / Values Affected | Proof Check |
| :--- | :--- | :--- | :--- |
| Rule 1 | Dropped exact duplicate rows | 50 rows removed (30,374 → 30,324) | `len(df) == 30324` |
| Rule 2 | Trimmed spaces and uppercased `sku_id` | 63 messy IDs fixed (96 → 33 distinct SKUs) | `df["sku_id"].nunique() == 33` |
| Rule 3 | Converted `selling_price` text to integer `price_inr` | All 30,324 rows converted | `price_inr` is integer; no blanks |
| Rule 4 | Set `units_sold > 1,000` to blank (`NaN`) | 12 outlier values blanked | `df["units_sold"].max() <= 1000` |
| Rule 5 | Kept all blank `units_sold` as blank (no 0 fill) | 254 total blanks kept (242 original + 12 from Rule 4) | `clean_df["units_sold"].isna().sum() == 254` |

### Blank `units_sold` Questions
- **Do I need this column?** Yes. It is used to calculate weekly demand, baselines, festive multipliers, and the final forecast.
- **What does a blank mean?** Missing or invalid data (unrecorded sales or entry errors over 1,000), not zero sales.
- **Would filling it invent information?** Yes. Filling with 0 would make real sales look lower and reduce the forecast. Leaving it blank lets `AVG()` ignore missing days honestly.

### Output Check
- `data/clean_daily_sales.csv`: 30,324 rows, 33 SKUs, 254 blank `units_sold` values.
- `data/weekly_demand.csv`: 4,332 rows; the 3 new SKUs (`SKU031`–`SKU033`) have 4 weeks each.

## B3 — Top 3 SKUs per Category by 4-Week Forecast INR Value

| category | rank_in_category | sku_id | sku_name | forecast_units_4w | forecast_value_inr | category_value_inr | share_pct |
| :--- | :---: | :--- | :--- | ---: | ---: | ---: | ---: |
| Beverages | 1 | SKU025 | Rose Sharbat 750ml | 3881.6 | 1009204.85 | 3307173.49 | 30.52 |
| Beverages | 2 | SKU024 | Coconut Water 200ml | 2607.2 | 860388.74 | 3307173.49 | 26.02 |
| Beverages | 3 | SKU022 | Filter Coffee 250g | 4907.6 | 760680.77 | 3307173.49 | 23.00 |
| Diyas & Decor | 1 | SKU012 | Rangoli Colour Set | 2230.6 | 1070670.31 | 2884140.83 | 37.12 |
| Diyas & Decor | 2 | SKU011 | Clay Diya Pack of 12 | 1641.5 | 878182.87 | 2884140.83 | 30.45 |
| Diyas & Decor | 3 | SKU015 | Torana Door Hanging | 1617.2 | 363876.34 | 2884140.83 | 12.62 |
| Dry Fruits | 1 | SKU006 | Almonds 500g | 1811.9 | 1938768.07 | 7915191.37 | 24.49 |
| Dry Fruits | 2 | SKU007 | Cashews 500g | 1830.2 | 1894293.36 | 7915191.37 | 23.93 |
| Dry Fruits | 3 | SKU008 | Raisins 500g | 1749.1 | 1609152.36 | 7915191.37 | 20.33 |
| Snacks | 1 | SKU016 | Namkeen Mix 400g | 6054.0 | 1119986.19 | 3056078.65 | 36.65 |
| Snacks | 2 | SKU020 | Masala Peanuts 200g | 3286.6 | 591581.14 | 3056078.65 | 19.36 |
| Snacks | 3 | SKU018 | Chakli 250g | 4530.7 | 475725.03 | 3056078.65 | 15.57 |
| Staples | 1 | SKU029 | Sugar 1kg | 5475.4 | 3449487.31 | 12136581.12 | 28.42 |
| Staples | 2 | SKU026 | Sunflower Oil 1L | 3447.4 | 2982037.91 | 12136581.12 | 24.57 |
| Staples | 3 | SKU030 | Ghee 500ml | 4818.3 | 2794611.32 | 12136581.12 | 23.03 |
| Sweets | 1 | SKU005 | Rasgulla Tin 1kg | 2344.6 | 1582578.83 | 5671597.85 | 27.90 |
| Sweets | 2 | SKU004 | Motichoor Ladoo 500g | 2830.3 | 1273620.09 | 5671597.85 | 22.46 |
| Sweets | 3 | SKU002 | Soan Papdi 500g | 1520.1 | 1254076.05 | 5671597.85 | 22.11 |

## E2. Model Card
- **Target & horizon:** Four-week demand forecast (`forecast_units` and `value_inr`) for weeks 145–148 (2025-10-06 to 2025-10-27) across the 30-SKU main cluster (`outputs/forecast_next4w.csv`, 120 rows; peaking in week 147 Diwali at 29,851.68 units / ₹1,22,22,900). Cold-start SKUs (`SKU031`–`SKU033`, launched 2025-09-08) are reported separately in `outputs/forecast_cold_start.csv` (₹40,43,766.28 total; 12 rows).
- **Data & period:** Synthetic daily sales (`data/raw_daily_sales.csv`: 30,374 rows, 242 `NULL` `units_sold`, 0 negative rows) cleaned to `data/clean_daily_sales.csv` (30,324 rows, 254 blanks preserved) and aggregated to `data/weekly_demand.csv` (4,332 rows, 33 SKUs, weeks 1–144, 2023-01-02 to 2025-10-05), joined with `data/sku_master.csv` and `data/calendar.csv`.
- **Method:**
  1. Clean daily sales: drop 50 exact duplicates, strip/uppercase `sku_id`, parse `price_inr` to integer, blank 12 entry errors (`units_sold > 1,000`), and keep other `NULL`s blank.
  2. Aggregate to weekly demand in SQL (`7.0 * AVG(units_sold)`, `MAX(price_inr)`).
  3. Compute each SKU's non-festive 12-week baseline (`[W-12, W-1]`, `is_festive_week = 0`, requiring ≥ 4 non-festive weeks—excluding `SKU031`–`SKU033` under R2).
  4. Estimate historical festive uplift multipliers (`actual / baseline`) per `(category, festival_label)` using only weeks ≤ origin.
  5. Forecast weeks `origin + 1` to `origin + 4` as `baseline × multiplier` with error bands (`lower_units`, `upper_units`), valuing cold-start SKUs (`SKU031`: ₹625, `SKU032`: ₹480, `SKU033`: ₹185) using each SKU's observed `price_inr` from `data/weekly_demand.csv` (matching the 12-row `outputs/forecast_cold_start.csv` total of ₹40,43,766.28).
- **Accuracy bounds:** Rolling backtest across origins 94, 113, and 134 (360 rows, C1) achieved 8.81% overall MAPE with uplift vs. 16.22% without uplift (-7.41 pp delta, C2; festive error dropped from 28.17% to 10.39%, non-festive stayed 7.69%). Using backtest relative error (`mu = 0.0192`, `s = 0.1115`, factors 0.8007 to 1.2377, C3; 96.67% in-band coverage), the 4-week cluster forecast (87,707.23 units; ₹3,49,70,763.31) spans 70,224.76 to 108,558.26 units.
- **Drift risks & re-fit triggers:**
  - Forecast error drift: Monitor 4-week rolling APE; re-fit if > 1.5× backtest average APE (8.81%).
  - Price/mix drift: Monitor category median `price_inr` vs. `sku_master.csv`; re-fit if median shifts > 15%.
  - Assortment/cold-start drift: Monitor unmapped or new `sku_id` share; re-fit if > 5% of rows lack ≥ 4 non-festive weeks.
- **Limitations:** Underlying data is synthetic; each festival has only two or three past occurrences (2023–2025); cold-start SKUs have only `n = 2` non-festive weeks (making `1.96 × SE` intervals ~6.5× narrower than a `t`-interval with 12.71); and the Navratri check (14.72% APE) has in-sample multiplier leakage.
