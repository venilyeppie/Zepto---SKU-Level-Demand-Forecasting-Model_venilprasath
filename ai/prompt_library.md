## D1. Part B — Festive Multipliers (R2, R3, R4)

### Task
Write two Python functions in `forecast.py` using `pandas`:
1. `baseline(weekly_df, sku_id, week_no)` implementing rule R2.
2. `festive_multipliers(origin, weekly_df, sku_master_df)` implementing rules R3 and R4 using only historical data up to `origin`.

### Context
Use only these inputs and typed columns:
- `data/weekly_demand.csv`: `sku_id` (`str`), `week_no` (`int`), `weekly_units` (`float`, nullable), `is_festive_week` (`int`, `0` or `1`), `festival_label` (`str`, nullable), `price_inr` (`float`).
- `data/sku_master.csv`: `sku_id` (`str`), `category` (`str`).

Rules:
- **R2 (Baseline):** Over `[week_no - 12, week_no - 1]`, keep non-festive rows (`is_festive_week == 0`) with non-null `weekly_units`. Return `None` if fewer than `4` weeks qualify; otherwise return the mean.
- **R3 (Ratio):** Restrict to `week_no <= origin`, join `category` from `sku_master.csv`, and for each festive row (`is_festive_week == 1`, non-null `weekly_units`) compute `weekly_units / baseline` (skip if baseline is `None` or `0`).
- **R4 (Multiplier):** Aggregate ratios by `(category, festival_label)` to compute mean `multiplier` and observation count `n_obs`.

### Constraints
- Use only the columns listed; do not invent new columns.
- List assumptions instead of guessing for unclear edge cases (e.g., missing categories, whitespace/case in `sku_id`, or zero values).
- Never allow rows with `week_no > origin` into `festive_multipliers`.
- Do not modify input CSV files; use only the Python standard library and `pandas`.

### Format
1. Short bulleted assumptions list.
2. Clean Python code block with docstrings and brief R2/R3/R4 comments.
3. DataFrame output with columns: `category`, `festival_label`, `multiplier`, `n_obs`.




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
