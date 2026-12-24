-- Dashboard Measure: Total Requests
-- Reporting scope: November 2025 to October 2026.
-- Source: Validated monthly_data table.
-- Count unique eligible request numbers, not accepted rows.
-- Rejected records are excluded by the loading pipeline.
-- Assumes the table contains the intended reporting dataset.
-- Accepted rows: 31,426
-- Unique requests: 30,345
-- Additional duplicate occurrences: 1,081

SELECT
    COUNT(DISTINCT REQ_NO) AS requests
FROM monthly_data;
