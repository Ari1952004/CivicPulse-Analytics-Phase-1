-- Dashboard Measure: Categories
-- Reporting scope: November 2025 to October 2026.
-- Source: Validated monthly_data table.
-- Rejected records are excluded by the loading pipeline.
-- Assumes the table contains the intended reporting dataset.
-- Normalize missing and empty category values to Unknown.

SELECT
    COUNT(DISTINCT COALESCE(NULLIF(TRIM(CATEGORY), ''), 'Unknown')) AS categories
FROM monthly_data;
