WITH sku_totals AS (
    SELECT
        f.sku_id,
        COALESCE(m.sku_name, f.sku_id) AS sku_name,
        COALESCE(m.category, 'Uncategorized') AS category,
        SUM(f.forecast_units) AS total_forecast_units,
        SUM(f.value_inr) AS forecast_value_inr
    FROM forecast_next4w AS f
    LEFT JOIN sku_master AS m
        ON UPPER(TRIM(f.sku_id)) = UPPER(TRIM(m.sku_id))
    GROUP BY
        f.sku_id,
        COALESCE(m.sku_name, f.sku_id),
        COALESCE(m.category, 'Uncategorized')
),
category_shares AS (
    SELECT
        category,
        sku_id,
        sku_name,
        total_forecast_units,
        forecast_value_inr,
        SUM(forecast_value_inr) OVER (PARTITION BY category) AS category_value_inr,
        ROUND(
            100.0 * forecast_value_inr / NULLIF(SUM(forecast_value_inr) OVER (PARTITION BY category), 0),
            2
        ) AS share_pct,
        ROW_NUMBER() OVER (
            PARTITION BY category
            ORDER BY forecast_value_inr DESC, sku_id ASC
        ) AS rank_in_category
    FROM sku_totals
)
SELECT
    category,
    rank_in_category,
    sku_id,
    sku_name,
    ROUND(total_forecast_units, 1) AS forecast_units_4w,
    ROUND(forecast_value_inr, 2) AS forecast_value_inr,
    ROUND(category_value_inr, 2) AS category_value_inr,
    share_pct
FROM category_shares
WHERE rank_in_category <= 3
ORDER BY
    category ASC,
    rank_in_category ASC;
