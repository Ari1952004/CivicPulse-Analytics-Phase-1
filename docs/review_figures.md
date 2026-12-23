# Review Figures - Dashboard Headline Figures (November 2025 to October 2026)

Status: Preliminary - Awaiting Comparison Against the Running Dashboard and Client Approval

## Dashboard Headline Figures

| Measure | Dashboard Figure |
|---|---|
| Requests | 31,722 |
| Areas | 21 |
| Categories | 21 |

These figures were independently calculated from the complete 12-month source dataset using the dashboard logic from `Streamlit Dashboard/App.py` (branch `origin/main`). All three SQL results match the dashboard headline figures exactly.

## Source Files and Reporting Scope

- Source files: all 12 monthly CSVs in `data/raw/`
  - `AEFS_requests_2025_11.csv` through `AEFS_requests_2025_12.csv`
  - `AEFS_requests_2026_01.csv` through `AEFS_requests_2026_10.csv`
- Reporting scope: November 2025 to October 2026 (all 12 months)
- Total records across the 12 source files: 31,722
- Database: `database/analytics.duckdb` (read-only access; schema and data not modified; the dashboard SQL reads the source CSVs directly so the existing database is not overwritten)
- Default dashboard filters: all categories selected, all areas selected, raised-date range from the minimum to maximum valid raised date

## SQL File Paths

- `sql/dashboard_requests.sql`
- `sql/dashboard_areas.sql`
- `sql/dashboard_categories.sql`

## Calculation Rules (reproduced from `Streamlit Dashboard/App.py`)

The dashboard reads `RAISED_ON, CATEGORY, SITE, STATUS, PRIORITY, source_file` from the data, then:

- `raised_date = pd.to_datetime(RAISED_ON.str.strip(), format="mixed", errors="coerce", dayfirst=False)` — unparseable dates become NaT and are excluded; with the default date range (min to max of all valid raised dates), every row with a parseable date passes the filter.
- `category = CATEGORY.fillna("").str.strip().replace("", "Unknown")`
- `area = SITE.fillna("").str.strip().replace("", "Unknown")`
- `Requests = len(filtered)` — a **row count**, not `COUNT(DISTINCT REQ_NO)`.
- `Areas = filtered["area"].nunique()` — distinct normalized areas.
- `Categories = filtered["category"].nunique()` — distinct normalized categories.

Note: `COUNT(DISTINCT)` ignores SQL NULL, so NULL/empty `SITE`/`CATEGORY` values are explicitly normalized to `'Unknown'` in the SQL to match the dashboard.

## Actual Executed SQL Results

Queries were executed against the complete 12-month dataset (source CSVs read read-only via DuckDB through `py`; the existing database was not modified) using the saved SQL files:

- `sql/dashboard_requests.sql` -> Requests: 31,722
- `sql/dashboard_areas.sql` -> Areas: 21
- `sql/dashboard_categories.sql` -> Categories: 21

All three SQL results match the figures independently calculated from the complete source dataset using the dashboard logic.

## Verification Results

- Requests: 31,722 == total rows across the 12 monthly CSVs (no empty/unparseable `RAISED_ON` rows were present, so the default date filter excluded nothing).
- Areas: 21 distinct normalized areas (20 non-null site values + 1 `'Unknown'` bucket for the NULL `SITE` rows).
- Categories: 21 distinct normalized categories.

## Preservation Statement

The existing SQL queries (`sql/review_total_requests.sql`, `sql/review_completed_requests.sql`, `sql/review_open_requests.sql`) and `docs/measures.md` have been preserved unchanged. No existing pipeline functionality was modified, the database was not overwritten, and nothing was committed or pushed.


