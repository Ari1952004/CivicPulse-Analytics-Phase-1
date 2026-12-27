import duckdb
import pandas as pd
import numpy as np
from pathlib import Path

rng = np.random.default_rng(42)

rows = 1200
start = pd.Timestamp("2025-11-01")
end = pd.Timestamp("2026-10-31")

# Check the values before creating the demo data
if rows <= 0:
    raise ValueError("Please enter a valid number of rows.")

if start >= end:
    raise ValueError("End date should be after the start date.")

print("Creating demo data...")
print("Total rows:", rows)
print("Date range:", start.date(), "to", end.date())

raised_dates = pd.to_datetime(
    rng.integers(start.value // 10**9, end.value // 10**9, rows),
    unit="s"
).normalize()

statuses = rng.choice(
    ["COMPLETED", "PENDING", "ON HOLD", "IN PROGRESS"],
    rows,
    p=[0.65, 0.18, 0.08, 0.09]
)

data = pd.DataFrame({
    "REQ_NO": [f"DEMO-REQ-{i:05d}" for i in range(1, rows + 1)],
    "RAISED_ON": raised_dates.strftime("%Y-%m-%d"),
    "COMPLETED_ON": None,
    "CATEGORY": rng.choice(
        ["Plumbing", "Electrical", "Carpentry", "Housekeeping",
         "Security", "Civil", "Landscaping"],
        rows
    ),
    "SITE": rng.choice(
        ["Demo Site A", "Demo Site B", "Demo Site C",
         "Demo Site D", "Demo Site E"],
        rows
    ),
    "STATUS": statuses,
    "SOURCE": rng.choice(["App", "Email", "Phone", "Portal"], rows),
    "RESIDENT": [f"Demo Resident {i:04d}" for i in range(1, rows + 1)],
    "MOBILE": ["DEMO-NO-MOBILE"] * rows,
    "FLAT": [f"DEMO-FLAT-{i:04d}" for i in range(1, rows + 1)],
    "PRIORITY": rng.choice(["P1", "P2", "P3"], rows, p=[0.15, 0.35, 0.50]),
    "source_file": ["SYNTHETIC_DEMO_DATA"] * rows
})

for i in range(rows):
    if statuses[i] == "COMPLETED":
        completed_date = raised_dates[i] + pd.Timedelta(
            days=int(rng.integers(1, 15))
        )
        data.loc[i, "COMPLETED_ON"] = completed_date.strftime("%Y-%m-%d")

output_dir = Path("data")
output_dir.mkdir(exist_ok=True)

db_path = output_dir / "analytics_demo.duckdb"

if db_path.exists():
    db_path.unlink()

con = duckdb.connect(str(db_path))

con.register("demo_data", data)
con.execute("CREATE TABLE monthly_data AS SELECT * FROM demo_data")
con.unregister("demo_data")

con.execute("""
    CREATE TABLE rejects (
        reject_id BIGINT,
        raw_id BIGINT,
        req_no VARCHAR,
        source_filename VARCHAR,
        source_row_number INTEGER,
        reason_code VARCHAR,
        reason_description VARCHAR,
        original_record JSON,
        rejected_at TIMESTAMP
    )
""")

con.execute("""
    INSERT INTO rejects
    SELECT
        i,
        NULL,
        'DEMO-REJECT-' || CAST(i AS VARCHAR),
        'SYNTHETIC_DEMO_DATA',
        i,
        'COMPLETED_BEFORE_RAISED',
        'Synthetic demonstration rejection',
        '{"demo": true}'::JSON,
        CURRENT_TIMESTAMP
    FROM range(1, 21) t(i)
""")

print("Synthetic demo database created successfully.")
print("Accepted demo records:", con.execute(
    "SELECT COUNT(*) FROM monthly_data"
).fetchone()[0])
print("Rejected demo records:", con.execute(
    "SELECT COUNT(*) FROM rejects"
).fetchone()[0])
print("Database:", db_path)

con.close()
