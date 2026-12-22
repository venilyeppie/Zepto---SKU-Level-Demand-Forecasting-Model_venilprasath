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

### Format
1. A short bullet list of assumptions.
2. One clean Python code block with both functions and brief comments showing R2, R3, and R4.
3. Output DataFrame columns: `category`, `festival_label`, `multiplier`, `n_obs`.
