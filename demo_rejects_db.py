
from pathlib import Path
import json
import duckdb

PROJECT_DIR = Path(__file__).resolve().parent
DB_PATH = PROJECT_DIR / "database" / "analytics.duckdb"


def main():
    if not DB_PATH.exists():
        print(f"Database not found: {DB_PATH}")
        return

    con = duckdb.connect(str(DB_PATH))

    # Sample rejected record WITHOUT personal information
    original_record = {
        "REQ_NO": "",
        "RAISED_ON": "2026-12-01 10:30:00",
        "COMPLETED_ON": "",
        "CATEGORY": "Road Maintenance",
        "SITE": "Chennai",
        "STATUS": "Open",
        "SOURCE": "Mobile App",
        "PRIORITY": "P2"
    }

    try:
        # Check whether rejects table exists
        table_exists = con.execute("""
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_name = 'rejects'
        """).fetchone()[0]

        if not table_exists:
            print("ERROR: rejects table does not exist.")
            return

        con.execute("""
            INSERT INTO rejects (
                raw_id,
                req_no,
                source_filename,
                source_row_number,
                reason_code,
                reason_description,
                original_record
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, [
            1001,
            None,
            "rejects_test.csv",
            2,
            "MISSING_REQ_NO",
            "Request number is missing",
            json.dumps(original_record)
        ])

        print("Sample rejected record inserted successfully.")

        # Display only non-personal information
        result = con.execute("""
            SELECT
                reject_id,
                raw_id,
                source_filename,
                reason_code,
                reason_description
            FROM rejects
            WHERE source_filename = 'rejects_test.csv'
              AND raw_id = 1001
            ORDER BY reject_id DESC
            LIMIT 1
        """).fetchone()

        if result:
            print("\nInserted reject record:")
            print("Reject ID:", result[0])
            print("Raw ID:", result[1])
            print("Source file:", result[2])
            print("Reason code:", result[3])
            print("Reason:", result[4])

    except Exception as error:
        print("ERROR:", error)

    finally:
        con.close()


if __name__ == "__main__":
    main()
