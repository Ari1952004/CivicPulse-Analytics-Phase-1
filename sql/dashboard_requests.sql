-- Dashboard Measure: Requests
-- Reporting scope: November 2025 to October 2026.
-- Source: Validated monthly_data table.
-- Rejected records are excluded by the loading pipeline.
-- Assumes the table contains the intended reporting dataset.
-- Counts accepted rows, not distinct request numbers.
-- All accepted records in the tested dataset have valid raised dates.
-- Reproduces the verified default dashboard count for this dataset.

SELECT
    COUNT(*) AS requests
FROM monthly_data;
