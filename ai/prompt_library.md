# Prompt Library

## D1. Part B — Festive Multipliers (R2, R3, R4)

### Task
Write two Python functions using `pandas` for `forecast.py`:
1. `baseline(weekly_df, sku_id, week_no)` for **R2** (normal weekly sales).
2. `festive_multipliers(origin, weekly_df, sku_master_df)` for **R3 and R4** (festive uplift multipliers using only past weeks).

### Context
Use these two tables:

**`data/weekly_demand.csv`**
- `sku_id` (`str`): product ID (e.g., `"SKU001"`)
- `week_no` (`int`): week number (1 to 148)
- `weekly_units` (`float`, nullable): units sold that week
- `is_festive_week` (`int`): `1` for festive, `0` for normal
- `festival_label` (`str`, nullable): festival name (blank if not festive)
- `price_inr` (`float`): unit price in INR

**`data/sku_master.csv`**
- `sku_id` (`str`): product ID
- `category` (`str`): product category

**Rules:**
- **R2 (Baseline):** Look at the 12 weeks before `week_no` (`week_no - 12` to `week_no - 1`). Keep only non-festive weeks (`is_festive_week == 0`) with non-null `weekly_units`. If there are fewer than 4 weeks, return `None`. Otherwise, return the average.
- **R3 (Ratio):** Keep only weeks `<= origin` (no future data). Join `category` from `sku_master.csv`. For each festive week with non-null `weekly_units`, divide `weekly_units` by its R2 baseline (skip if baseline is `None` or `0`).
- **R4 (Multiplier):** Group those ratios by `(category, festival_label)` and take the mean (`multiplier`) and count (`n_obs`).

### Constraints
- **Use only the columns listed** above. Do not invent new columns.
- **List assumptions instead of guessing** for any unclear edge case (like missing categories or zero sales).
- Never use rows where `week_no > origin` inside `festive_multipliers`.
- Do not modify the input CSV files.
- Use only Python standard library and `pandas`.




## D3. Reusable Entry — Category Festive Uplift SQL (SQLite)

- **Name:** Category Festive Uplift Audit SQL
- **Use When:** Generating or reviewing a SQLite query that computes festive-week uplift by category against a prior 12-week non-festive baseline.
- **Inputs:** `{target_week}`, `{baseline_start}`, `{baseline_end}`, `{festival_label}`, `{cleaned_table}`, `{sku_table}`, `{calendar_table}`
- **Prompt:**
  Write a SQLite query using `{cleaned_table}`, `{sku_table}`, and `{calendar_table}` to calculate festive uplift by category for `{target_week}` (`{festival_label}`):
  1. Normalize `sku_id` with `UPPER(TRIM(...))` when joining `{sku_table}` and exclude rows where `weekly_units IS NULL`.
  2. Compute the baseline average using only non-festive weeks (`is_festive_week = 0`) between `{baseline_start}` and `{baseline_end}` (`{target_week} - 12` to `{target_week} - 1`).
  3. Compute uplift for `{target_week}` using `ROUND(1.0 * w.units / b.base_units, 2)` to avoid SQLite integer-division truncation.
  4. Use only the columns listed above; list assumptions instead of guessing for any edge case.
- **Check Before Sending:**
  - [ ] Target week verified against `calendar` (`week_no = 96` is `Diwali`, not `95` `Diwali run-up`).
  - [ ] Lookback window covers `{target_week} - 12` to `{target_week} - 1` (`84–95` for Diwali, not shifted `83–94`).
  - [ ] Festive weeks excluded from baseline (`is_festive_week = 0`; confirmed weeks `86`, `88`, `92`, `93`, `95` had `is_festive_week = 1`).
  - [ ] Cleaned `weekly_demand` table used instead of `raw_daily_sales` (`30,374` raw rows had `242` `NULL` `units_sold`, `0` negative).
  - [ ] Join keys normalized (`UPPER(TRIM(sku_id))`) and uplift uses `1.0 *` float division to prevent SQLite truncation.
- **Last Updated:** 2026-12-22

### Format
1. A short bullet list of assumptions.
2. One clean Python code block with both functions and brief comments showing R2, R3, and R4.
3. Output DataFrame columns: `category`, `festival_label`, `multiplier`, `n_obs`.
