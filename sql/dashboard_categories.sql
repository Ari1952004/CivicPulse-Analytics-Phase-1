-- Dashboard Measure: Categories
-- Reporting scope: November 2025 to October 2026.
-- Source: Validated monthly_data table.
-- Rejected records are excluded by the loading pipeline.
-- Assumes the table contains the intended reporting dataset.
-- Normalize missing and empty category values to Unknown.

SELECT
    COUNT(DISTINCT COALESCE(NULLIF(TRIM(CATEGORY), ''), 'Unknown')) AS categories,
    COUNT(
        CASE
            WHEN CATEGORY IS NULL OR TRIM(CATEGORY) = ''
            THEN 1
        END
    ) AS missing_category_count
FROM monthly_data;
