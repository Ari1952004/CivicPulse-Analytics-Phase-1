-- Dashboard Measure: Areas (November 2025 to October 2026, default filters)
-- Reproduces Streamlit Dashboard/App.py headline metric "Areas".
--
-- Dashboard logic (Streamlit Dashboard/App.py):
--   area = SITE.fillna("").astype(str).str.strip().replace("", "Unknown")
--   Areas = filtered["area"].nunique()   -- distinct normalized areas
--
-- Default filters: all categories, all areas, full raised-date range, so all
-- rows with a parseable date are included. NULL/empty SITE values are
-- normalized to "Unknown" (COUNT(DISTINCT) ignores NULL, so NULL must be
-- converted explicitly to match the dashboard).
--
-- Source files: data/raw/AEFS_requests_2025_*.csv, data/raw/AEFS_requests_2026_*.csv
SELECT
    COUNT(DISTINCT area) AS areas
FROM (
    SELECT
        "RAISED_ON",
        CASE
            WHEN "SITE" IS NULL OR TRIM("SITE") = '' THEN 'Unknown'
            ELSE TRIM("SITE")
        END AS area
    FROM (
        SELECT * FROM read_csv_auto('data/raw/AEFS_requests_2025_*.csv', all_varchar=true)
        UNION ALL
        SELECT * FROM read_csv_auto('data/raw/AEFS_requests_2026_*.csv', all_varchar=true)
    )
)
WHERE "RAISED_ON" IS NOT NULL
  AND TRIM("RAISED_ON") <> '';
