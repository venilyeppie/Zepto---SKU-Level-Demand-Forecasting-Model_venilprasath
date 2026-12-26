from pathlib import Path
import pandas as pd

INPUT_PATH = Path("data/raw_daily_sales.csv")
OUTPUT_PATH = Path("data/clean_daily_sales.csv")

def report_stats(label, df):
    skus = df["sku_id"].nunique(dropna=True) if "sku_id" in df.columns else 0
    print(f"{label}: rows={len(df)}, distinct_sku_id={skus}")

df = pd.read_csv(INPUT_PATH)
report_stats("initial (raw)", df)

# Rule 1: drop exact duplicates
report_stats("rule 1 before", df)
df = df.drop_duplicates().reset_index(drop=True)
report_stats("rule 1 after ", df)

# Rule 2: strip spaces and uppercase sku_id
report_stats("rule 2 before", df)
df["sku_id"] = df["sku_id"].astype("string").str.strip().str.upper()
report_stats("rule 2 after ", df)

# Rule 3: selling_price -> whole number price_inr
report_stats("rule 3 before", df)
price_col = "selling_price" if "selling_price" in df.columns else "price_inr"
df["price_inr"] = (
    df[price_col]
    .astype("string")
    .str.replace(r"(?i)(?:rs\.?|₹|,|\s)", "", regex=True)
)
df["price_inr"] = pd.to_numeric(df["price_inr"], errors="coerce").round().astype("Int64")
report_stats("rule 3 after ", df)

# Rule 4: units_sold > 1000 -> blank
report_stats("rule 4 before", df)
units = pd.to_numeric(df["units_sold"], errors="coerce")
df["units_sold"] = units.mask(units > 1000)
report_stats("rule 4 after ", df)

# Rule 5: keep other blanks as blank (not 0)
report_stats("rule 5 before", df)
df["units_sold"] = pd.to_numeric(df["units_sold"], errors="coerce")
report_stats("rule 5 after ", df)

out_cols = [c for c in ["sale_date", "sku_id", "units_sold", "price_inr"] if c in df.columns]
df[out_cols].to_csv(OUTPUT_PATH, index=False)
print(f"Saved {OUTPUT_PATH} ({len(df)} rows)")
