-- Dashboard Measure: Requests (November 2025 to October 2026, default filters)
-- Reproduces Streamlit Dashboard/App.py headline metric "Requests".
--
-- Dashboard logic (Streamlit Dashboard/App.py):
--   SELECT RAISED_ON, CATEGORY, SITE, STATUS, PRIORITY, source_file
--   FROM monthly_data
--   raised_date = pd.to_datetime(RAISED_ON.str.strip(), format="mixed",
--                                errors="coerce", dayfirst=False)
--   date_mask   = raised_date.dt.date.between(start_date, end_date)
--               where default range = min to max of all valid raised dates
--   category    = CATEGORY.fillna("").str.strip().replace("", "Unknown")
--   area        = SITE.fillna("").str.strip().replace("", "Unknown")
--   filtered    = data[date_mask & category.isin(all) & area.isin(all)]
--   Requests    = len(filtered)   -- row count, NOT COUNT(DISTINCT REQ_NO)
--
-- With the default (full) date range every row with a parseable RAISED_ON
-- passes the date mask. All 12 monthly CSV files are read directly
-- (read-only; the existing database is not modified). The dashboard's lenient
-- pandas date parsing accepts every RAISED_ON value, and there are no empty
-- RAISED_ON rows, so this equals the total row count.
--
-- Source files: data/raw/AEFS_requests_2025_*.csv, data/raw/AEFS_requests_2026_*.csv
SELECT
    COUNT(*) AS requests
FROM (
    SELECT * FROM read_csv_auto('data/raw/AEFS_requests_2025_*.csv', all_varchar=true)
    UNION ALL
    SELECT * FROM read_csv_auto('data/raw/AEFS_requests_2026_*.csv', all_varchar=true)
)
WHERE "RAISED_ON" IS NOT NULL
  AND TRIM("RAISED_ON") <> '';
