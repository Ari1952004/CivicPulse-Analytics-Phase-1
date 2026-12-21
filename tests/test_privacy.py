
import duckdb
import pandas as pd

from load_data import load_one_file, PERSONAL_COLUMNS


def test_personal_columns_are_not_saved_in_database(tmp_path):
    raw_file = tmp_path / "AEFS_requests_2025_11.csv"
    database_file = tmp_path / "test_privacy.duckdb"

    # Test data contains personal information deliberately.
    df = pd.DataFrame({
        "REQ_NO": ["REQ001"],
        "RAISED_ON": ["2025-11-01"],
        "COMPLETED_ON": ["2025-11-02"],
        "CATEGORY": ["Plumbing"],
        "SITE": ["Aravali Heights"],
        "STATUS": ["Closed"],
        "SOURCE": ["Mobile App"],
        "RESIDENT": ["Test Resident"],
        "MOBILE": ["9999999999"],
        "FLAT": ["A101"],
        "PRIORITY": ["P2"],
    })

    df.to_csv(raw_file, index=False)

    con = duckdb.connect(str(database_file))

    try:
        count = load_one_file(con, raw_file)

        columns = [
            row[1]
            for row in con.execute(
                "PRAGMA table_info(monthly_data)"
            ).fetchall()
        ]

        assert count == 1

        for column in PERSONAL_COLUMNS:
            assert column not in columns

        stored_data = con.execute(
            "SELECT * FROM monthly_data"
        ).fetchdf()

        assert "Test Resident" not in stored_data.to_string()
        assert "9999999999" not in stored_data.to_string()
        assert "A101" not in stored_data.to_string()

    finally:
        con.close()
