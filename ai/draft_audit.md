# Draft SQL Audit (Part D2)

## 1. Draft Query Output (Raw Tables, Week 95)
| category | diwali_week_units | base_units | uplift |
| :--- | ---: | ---: | ---: |
| Beverages | 3415.0 | 3036.0 | 1.12 |
| Diyas & Decor | 1905.0 | 1280.0 | 1.49 |
| Dry Fruits | 1953.0 | 1192.0 | 1.64 |
| Snacks | 4829.0 | 3545.0 | 1.36 |
| Staples | 4112.0 | 4034.0 | 1.02 |
| Sweets | 2362.0 | 1600.0 | 1.48 |

## 2. Defects Found & Fixed
1. **Wrong Diwali week (`week_no = 95`)**
   - Proof: `calendar` shows week `95` is `Diwali run-up` and week `96` is `Diwali`.
   - Fix: Filter final output on `w.week_no = 96`.
2. **Festive weeks included in baseline**
   - Proof: Festive weeks inside `83–95` include `86` (Raksha Bandhan), `88` (Ganesh Chaturthi), `92` (Navratri), `93` (Navratri), and `95` (Diwali run-up).
   - Fix: Exclude festive weeks (`is_festive_week = 0`) from the baseline calculation.
3. **Shifted 12-week lookback window (`83–94`)**
   - Proof: The 12 weeks immediately before Diwali (week `96`) are `84–95`.
   - Fix: Use `week_no BETWEEN 84 AND 95` for the baseline window.
4. **Raw table anomalies (`raw_daily_sales`)**
   - Proof: Raw table contains `30,374` rows with `242` `NULL` `units_sold` values (`0` negative).
   - Fix: Query the cleaned `weekly_demand` table with `weekly_units IS NOT NULL` and normalized `sku_id` joins.
5. **Integer-division / float safety**
   - Proof: Running `SELECT 100 / 200 AS wrong, 1.0 * 100 / 200 AS right;` in SQLite returned `wrong = 0` and `right = 0.5`.
   - Fix: Compute uplift with `1.0 * w.units / b.base_units`.

## 3. Corrected Query Output (`weekly_demand`, Week 96)
| category | diwali_week_units | base_units | uplift |
| :--- | ---: | ---: | ---: |
| Beverages | 3970.000000 | 3383.0 | 1.17 |
| Diyas & Decor | 3033.166667 | 942.0 | 3.22 |
| Dry Fruits | 2689.000000 | 1184.0 | 2.27 |
| Snacks | 6813.166667 | 3683.0 | 1.85 |
| Staples | 5162.000000 | 4060.0 | 1.27 |
| Sweets | 3670.000000 | 1493.0 | 2.46 |

## 4. Before-and-After Uplift by Category
| category | uplift_draft | uplift_corrected | diff |
| :--- | ---: | ---: | ---: |
| Beverages | 1.12 | 1.17 | 0.05 |
| Diyas & Decor | 1.49 | 3.22 | 1.73 |
| Dry Fruits | 1.64 | 2.27 | 0.63 |
| Snacks | 1.36 | 1.85 | 0.49 |
| Staples | 1.02 | 1.27 | 0.25 |
| Sweets | 1.48 | 2.46 | 0.98 |






# Draft SQL Audit (Part D2)

## 1. Draft Query Output (Raw Tables, Week 95)

| category | diwali_week_units | base_units | uplift |
| :--- | ---: | ---: | ---: |
| Beverages | 3415.0 | 3036.0 | 1.12 |
| Diyas & Decor | 1905.0 | 1280.0 | 1.49 |
| Dry Fruits | 1953.0 | 1192.0 | 1.64 |
| Snacks | 4829.0 | 3545.0 | 1.36 |
| Staples | 4112.0 | 4034.0 | 1.02 |
| Sweets | 2362.0 | 1600.0 | 1.48 |

## 2. Defects Found & Fixed

1. **Wrong Diwali week (`week_no = 95`)**
   - *Proof:* `calendar` shows week `95` is `Diwali run-up` and week `96` is `Diwali`.
   - *Fix:* Filter final output on `w.week_no = 96`.
2. **Festive weeks included in baseline**
   - *Proof:* Festive weeks inside `83`–`95` include `86` (Raksha Bandhan), `88` (Ganesh Chaturthi), `92` (Navratri), `93` (Navratri), and `95` (Diwali run-up).
   - *Fix:* Exclude festive weeks (`is_festive_week = 0`) from the baseline calculation.
3. **Shifted 12-week lookback window (`83`–`94`)**
   - *Proof:* The 12 weeks immediately before Diwali (week `96`) are `84`–`95`.
   - *Fix:* Use `week_no BETWEEN 84 AND 95` for the baseline window.
4. **Raw table anomalies (`raw_daily_sales`)**
   - *Proof:* Raw table contains `30,374` rows with `242` `NULL` `units_sold` values (`0` negative).
   - *Fix:* Query the cleaned `weekly_demand` table with `weekly_units IS NOT NULL` and normalized `sku_id` joins.
5. **Integer-division / float safety**
   - *Proof:* Running `SELECT 100 / 200 AS wrong, 1.0 * 100 / 200 AS right;` in SQLite returned `wrong = 0` and `right = 0.5`.
   - *Fix:* Compute uplift with `1.0 * w.units / b.base_units`.

## 3. Corrected Query Output (`weekly_demand`, Week 96)

| category | diwali_week_units | base_units | uplift |
| :--- | ---: | ---: | ---: |
| Beverages | 3970.000000 | 3383.0 | 1.17 |
| Diyas & Decor | 3033.166667 | 942.0 | 3.22 |
| Dry Fruits | 2689.000000 | 1184.0 | 2.27 |
| Snacks | 6813.166667 | 3683.0 | 1.85 |
| Staples | 5162.000000 | 4060.0 | 1.27 |
| Sweets | 3670.000000 | 1493.0 | 2.46 |

## 4. Before-and-After Uplift by Category

| category | uplift_draft | uplift_corrected | diff |
| :--- | ---: | ---: | ---: |
| Beverages | 1.12 | 1.17 | 0.05 |
| Diyas & Decor | 1.49 | 3.22 | 1.73 |
| Dry Fruits | 1.64 | 2.27 | 0.63 |
| Snacks | 1.36 | 1.85 | 0.49 |
| Staples | 1.02 | 1.27 | 0.25 |
| Sweets | 1.48 | 2.46 | 0.98 |

## 5. Explanation

The corrected uplifts are higher because they measure the actual Diwali week (`96`) rather than the run-up week (`95`) and compute the baseline from non-festive weeks (`84`–`95`) on cleaned `weekly_demand` data, removing the downward pull from festive weeks and raw nulls.

## 5. Explanation
The corrected uplifts are higher because they measure the actual Diwali week (96) rather than the run-up week (95) and compute the baseline from non-festive weeks (84–95) on cleaned `weekly_demand` data, removing the downward pull from festive weeks and raw nulls.
