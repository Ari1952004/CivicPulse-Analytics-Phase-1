-- Dashboard Measure: Areas
-- Reporting scope: November 2025 to October 2026.
-- Source: Validated monthly_data table.
-- Rejected records are excluded by the loading pipeline.
-- Assumes the table contains the intended reporting dataset.
-- Normalize missing and empty area values to Unknown.

SELECT
    COUNT(DISTINCT COALESCE(NULLIF(TRIM(SITE), ''), 'Unknown')) AS areas
FROM monthly_data;
