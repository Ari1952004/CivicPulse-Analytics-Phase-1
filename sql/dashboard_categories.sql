-- Dashboard Measure: Categories (November 2025 to October 2026, default filters)
-- Reproduces Streamlit Dashboard/App.py headline metric "Categories".
--
-- Dashboard logic (Streamlit Dashboard/App.py):
--   category = CATEGORY.fillna("").astype(str).str.strip().replace("", "Unknown")
--   Categories = filtered["category"].nunique()   -- distinct normalized categories
--
-- Default filters: all categories, all areas, full raised-date range, so all
-- rows with a parseable date are included. NULL/empty CATEGORY values are
-- normalized to "Unknown" (COUNT(DISTINCT) ignores NULL, so NULL must be
-- converted explicitly to match the dashboard).
--
-- Source files: data/raw/AEFS_requests_2025_*.csv, data/raw/AEFS_requests_2026_*.csv
SELECT
    COUNT(DISTINCT category) AS categories
FROM (
    SELECT
        "RAISED_ON",
        CASE
            WHEN "CATEGORY" IS NULL OR TRIM("CATEGORY") = '' THEN 'Unknown'
            ELSE TRIM("CATEGORY")
        END AS category
    FROM (
        SELECT * FROM read_csv_auto('data/raw/AEFS_requests_2025_*.csv', all_varchar=true)
        UNION ALL
        SELECT * FROM read_csv_auto('data/raw/AEFS_requests_2026_*.csv', all_varchar=true)
    )
)
WHERE "RAISED_ON" IS NOT NULL
  AND TRIM("RAISED_ON") <> '';
