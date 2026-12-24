# Dashboard Measure Definitions

Status: Total Requests definition confirmed by the project owner. Direct client confirmation remains pending.

| Measure | Definition |
|---|---|
| Total Requests | Count of unique eligible request numbers in the validated monthly_data table, calculated using COUNT(DISTINCT REQ_NO). |
| Completed Requests | Count of eligible requests that have been completed. |
| Open Requests | Count of eligible requests without a completion date. |
| SLA Breaches | Count of requests exceeding their applicable SLA target. |
| SLA Compliance % | Percentage of eligible requests within SLA, calculated as (within-SLA requests / eligible requests) * 100. |

## Total Requests - Confirmed Definition

Total Requests counts unique eligible request numbers rather than total accepted rows.

SQL calculation:

```sql
SELECT COUNT(DISTINCT REQ_NO) AS requests
FROM monthly_data;
```

Rejected records are excluded by the validation pipeline.

The project owner confirmed this definition because direct client confirmation was not possible.

## Data Reconciliation

Reporting period: November 2025 to October 2026.

| Reconciliation Measure | Count |
|---|---:|
| Total raw records | 31,722 |
| Rejected records | 296 |
| Accepted rows | 31,426 |
| Unique eligible request numbers | 30,345 |
| Additional duplicate occurrences | 1,081 |
| Null request numbers | 0 |

Reconciliation checks:

- Raw records = Accepted rows + Rejected records
- 31,722 = 31,426 + 296
- Accepted rows = Unique request numbers + Additional duplicate occurrences
- 31,426 = 30,345 + 1,081

The accepted row count is retained separately for data reconciliation and must not be reported as the Total Requests business measure.

The duplicate difference represents additional occurrences of repeated request numbers, not necessarily erroneous records.

These figures were verified against the local DuckDB validation database containing all 12 months of data.

## Dashboard Alignment

The existing Streamlit dashboard counts accepted rows. Its Total Requests headline needs to be aligned with the confirmed unique request definition.

## Questions for Client Confirmation

1. How should open requests be handled in monthly SLA calculations?
2. What criteria define an eligible request?
3. What SLA targets should apply to different request categories or priorities?
