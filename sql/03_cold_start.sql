WITH non_festive_counts AS (
    SELECT
        UPPER(TRIM(w.sku_id)) AS sku_id,
        COUNT(DISTINCT w.week_no) AS non_festive_weeks
    FROM weekly_demand AS w
    WHERE w.week_no BETWEEN 133 AND 144
      AND w.is_festive_week = 0
      AND w.weekly_units IS NOT NULL
    GROUP BY UPPER(TRIM(w.sku_id))
)
SELECT
    m.sku_id,
    m.sku_name,
    m.category,
    m.launch_date,
    COALESCE(n.non_festive_weeks, 0) AS non_festive_weeks
FROM sku_master AS m
LEFT JOIN non_festive_counts AS n
    ON UPPER(TRIM(m.sku_id)) = n.sku_id
WHERE COALESCE(n.non_festive_weeks, 0) < 4
ORDER BY m.sku_id;
