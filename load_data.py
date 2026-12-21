
"""
12-Month Data to DuckDB Loader
Task 4: Privacy Protection + Idempotent Loading

Personal columns (RESIDENT, MOBILE, FLAT) are read from raw files
but are never stored in the analytical DuckDB table.
"""

from pathlib import Path
from datetime import datetime, timezone
import csv
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

import duckdb
import pandas as pd


PROJECT_DIR = Path(__file__).resolve().parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
DATABASE_DIR = PROJECT_DIR / "database"
LOG_DIR = PROJECT_DIR / "logs"

DB_PATH = DATABASE_DIR / "analytics.duckdb"
RUN_LOG_PATH = LOG_DIR / "run_log.csv"

TABLE_NAME = "monthly_data"

MONTHLY_CSV_PATTERN = re.compile(
    r"^AEFS_requests_(\d{4})_(\d{2})\.csv$",
    re.IGNORECASE,
)

STORED_CSV_PATTERN = re.compile(
    r"^AEFS_requests_month_\d{2}_(\d{4})_(\d{2})\.csv$",
    re.IGNORECASE,
)

MONTHLY_DOCX_PATTERN = re.compile(
    r"^(\d+)\s*month\b",
    re.IGNORECASE,
)

WORD_NAMESPACE = (
    "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
)

WORD_NAMESPACES = {
    "w": WORD_NAMESPACE[1:-1]
}

EXPECTED_COLUMNS = [
    "REQ_NO",
    "RAISED_ON",
    "COMPLETED_ON",
    "CATEGORY",
    "SITE",
    "STATUS",
    "SOURCE",
    "RESIDENT",
    "MOBILE",
    "FLAT",
    "PRIORITY",
]

# Personal information must never enter analytical tables.
PERSONAL_COLUMNS = [
    "RESIDENT",
    "MOBILE",
    "FLAT",
]

ANALYTICAL_COLUMNS = [
    column
    for column in EXPECTED_COLUMNS
    if column not in PERSONAL_COLUMNS
]

LOG_FIELDS = [
    "run_timestamp_utc",
    "source_file",
    "records_in_file",
    "status",
    "message",
]


def quote_identifier(identifier):
    """Safely quote a DuckDB identifier."""
    return '"' + identifier.replace('"', '""') + '"'


def write_run_log(source_file, record_count, status, message=""):
    """Write a log entry without storing raw personal information."""
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    new_file = not RUN_LOG_PATH.exists()

    with RUN_LOG_PATH.open(
        "a",
        newline="",
        encoding="utf-8"
    ) as log_file:

        writer = csv.DictWriter(
            log_file,
            fieldnames=LOG_FIELDS
        )

        if new_file:
            writer.writeheader()

        writer.writerow({
            "run_timestamp_utc": datetime.now(
                timezone.utc
            ).isoformat(),
            "source_file": source_file,
            "records_in_file": record_count,
            "status": status,
            "message": message,
        })


def month_sequence_number(year, month):
    """Return the dataset's 1-12 month number."""
    sequence_number = (year - 2025) * 12 + month - 10

    return (
        sequence_number
        if 1 <= sequence_number <= 12
        else None
    )


def read_monthly_docx(docx_path):
    """Read a monthly Word table using its fixed 11-column schema."""

    with ZipFile(docx_path) as document:
        document_xml = document.read("word/document.xml")

    root = ET.fromstring(document_xml)

    tables = root.findall(
        ".//w:tbl",
        WORD_NAMESPACES
    )

    if len(tables) != 1:
        raise ValueError(
            f"Expected exactly one data table in {docx_path.name}; "
            f"found {len(tables)}."
        )

    rows = tables[0].findall(
        "./w:tr",
        WORD_NAMESPACES
    )

    if not rows:
        raise ValueError(
            f"No table rows found in {docx_path.name}."
        )

    records = []

    for row_number, row in enumerate(rows, start=1):

        values = []

        for cell in row.findall(
            "./w:tc",
            WORD_NAMESPACES
        ):

            text_value = "".join(
                node.text or ""
                for node in cell.findall(
                    ".//w:t",
                    WORD_NAMESPACES
                )
            ).strip()

            span_element = cell.find(
                "./w:tcPr/w:gridSpan",
                WORD_NAMESPACES
            )

            span = (
                int(
                    span_element.get(
                        f"{WORD_NAMESPACE}val",
                        "1"
                    )
                )
                if span_element is not None
                else 1
            )

            if span < 1:
                raise ValueError(
                    f"Invalid merged-cell width in "
                    f"{docx_path.name}, row {row_number}."
                )

            values.append(text_value)
            values.extend([""] * (span - 1))

        if len(values) != len(EXPECTED_COLUMNS) + 1:
            raise ValueError(
                f"Unexpected table width in {docx_path.name}, "
                f"row {row_number}: expected 12 columns, "
                f"found {len(values)}."
            )

        values = values[:len(EXPECTED_COLUMNS)]

        if row_number == 1:

            if values[0].casefold() == "ioik":
                values[0] = "REQ_NO"

            if values != EXPECTED_COLUMNS:
                raise ValueError(
                    f"Unexpected table header in "
                    f"{docx_path.name}: {values}"
                )

        elif any(values):
            records.append(values)

    return pd.DataFrame(
        records,
        columns=EXPECTED_COLUMNS
    )


def migrate_existing_table(con):
    """
    Remove personal columns from an existing DuckDB table.

    Existing records are preserved. Only personal columns are removed.
    """

    table_exists = con.execute(
        """
        SELECT COUNT(*)
        FROM information_schema.tables
        WHERE table_name = ?
        """,
        [TABLE_NAME]
    ).fetchone()[0]

    if not table_exists:
        return

    existing_columns = [
        row[1]
        for row in con.execute(
            f"PRAGMA table_info({quote_identifier(TABLE_NAME)})"
        ).fetchall()
    ]

    personal_columns_found = [
        column
        for column in PERSONAL_COLUMNS
        if column in existing_columns
    ]

    if not personal_columns_found:
        print("Privacy migration: no personal columns found.")
        return

    safe_columns = [
        column
        for column in existing_columns
        if column not in PERSONAL_COLUMNS
    ]

    if not safe_columns:
        raise ValueError(
            "Cannot migrate database: no analytical columns remain."
        )

    migration_table = "monthly_data_privacy_migration"

    print(
        "Privacy migration: removing personal columns:",
        ", ".join(personal_columns_found)
    )

    con.execute("BEGIN TRANSACTION")

    try:

        con.execute(
            f"DROP TABLE IF EXISTS "
            f"{quote_identifier(migration_table)}"
        )

        selected_columns = ", ".join(
            quote_identifier(column)
            for column in safe_columns
        )

        con.execute(
            f"""
            CREATE TABLE {quote_identifier(migration_table)} AS
            SELECT {selected_columns}
            FROM {quote_identifier(TABLE_NAME)}
            """
        )

        con.execute(
            f"DROP TABLE {quote_identifier(TABLE_NAME)}"
        )

        con.execute(
            f"""
            ALTER TABLE {quote_identifier(migration_table)}
            RENAME TO {quote_identifier(TABLE_NAME)}
            """
        )

        con.execute("COMMIT")

        print("Privacy migration completed successfully.")

    except Exception:
        con.execute("ROLLBACK")
        raise


def load_one_file(con, source_path, replace_sources=()):
    """
    Replace previously loaded rows from the same source.

    Personal columns are removed before registering data with DuckDB.
    """

    source_name = source_path.name

    if source_path.suffix.casefold() == ".docx":
        df = read_monthly_docx(source_path)

    else:
        df = pd.read_csv(
            source_path,
            dtype=str,
            keep_default_na=False
        )

    if "source_file" in df.columns:
        raise ValueError(
            "Input data already contains a source_file column."
        )

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            "Input file is missing required columns: "
            + ", ".join(missing_columns)
        )

    # Remove personal information before database registration.
    df = df.drop(
        columns=PERSONAL_COLUMNS,
        errors="ignore"
    )

    # Keep only approved analytical columns.
    df = df[ANALYTICAL_COLUMNS].copy()

    # Add source tracking column.
    df["source_file"] = source_name

    record_count = len(df)

    # Final privacy assertion.
    if any(
        column in df.columns
        for column in PERSONAL_COLUMNS
    ):
        raise ValueError(
            "Privacy check failed: personal columns found."
        )

    con.register(
        "incoming_month",
        df
    )

    try:

        con.execute(
            f"""
            CREATE TABLE IF NOT EXISTS
            {quote_identifier(TABLE_NAME)} AS
            SELECT *
            FROM incoming_month
            WHERE 1 = 0
            """
        )

        target_columns = [
            row[1]
            for row in con.execute(
                f"PRAGMA table_info({quote_identifier(TABLE_NAME)})"
            ).fetchall()
        ]

        incoming_columns = list(df.columns)

        if target_columns != incoming_columns:
            raise ValueError(
                "Input schema does not match the existing DuckDB table. "
                f"Expected: {target_columns}; "
                f"Received: {incoming_columns}."
            )

        source_names = list(
            dict.fromkeys([
                source_name,
                *replace_sources
            ])
        )

        placeholders = ", ".join(
            "?" for _ in source_names
        )

        con.execute("BEGIN TRANSACTION")

        try:

            con.execute(
                f"""
                DELETE FROM {quote_identifier(TABLE_NAME)}
                WHERE source_file IN ({placeholders})
                """,
                source_names
            )

            con.execute(
                f"""
                INSERT INTO {quote_identifier(TABLE_NAME)}
                SELECT *
                FROM incoming_month
                """
            )

            con.execute("COMMIT")

        except Exception:
            con.execute("ROLLBACK")
            raise

    finally:
        con.unregister("incoming_month")

    return record_count


def main():

    RAW_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    DATABASE_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    LOG_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    # Find monthly CSV files.
    csv_candidates = [
        path
        for path in RAW_DIR.glob("*.csv")
        if MONTHLY_CSV_PATTERN.match(path.name)
    ]

    csv_candidates.extend(
        path
        for path in PROJECT_DIR.glob("*.csv")
        if MONTHLY_CSV_PATTERN.match(path.name)
    )

    csv_candidates.extend(
        path
        for path in PROJECT_DIR.parent.glob("*.csv")
        if MONTHLY_CSV_PATTERN.match(path.name)
    )

    csv_files = []
    csv_periods = set()

    for path in csv_candidates:

        match = MONTHLY_CSV_PATTERN.match(path.name)

        period = (
            int(match.group(1)),
            int(match.group(2))
        )

        if period not in csv_periods:
            csv_files.append(path)
            csv_periods.add(period)

    csv_months = set()

    for year, month in csv_periods:

        sequence_number = month_sequence_number(
            year,
            month
        )

        if sequence_number is not None:
            csv_months.add(sequence_number)

    # Find monthly Word files.
    monthly_docx_files = [
        path
        for path in PROJECT_DIR.glob("*.docx")
        if MONTHLY_DOCX_PATTERN.match(path.stem)
    ]

    docx_by_month = {
        int(
            MONTHLY_DOCX_PATTERN.match(path.stem).group(1)
        ): path.name
        for path in monthly_docx_files
    }

    fallback_docx_files = [
        path
        for path in monthly_docx_files
        if int(
            MONTHLY_DOCX_PATTERN.match(path.stem).group(1)
        ) not in csv_months
    ]

    source_files = sorted(
        csv_files + fallback_docx_files,
        key=lambda path: path.name.casefold()
    )

    # Connect to database.
    con = duckdb.connect(str(DB_PATH))

    successes = 0
    failures = 0
    existing_csv_sources_by_period = {}

    try:

        # Remove personal columns from any older database.
        migrate_existing_table(con)

        if not source_files:

            table_exists = con.execute(
                """
                SELECT COUNT(*)
                FROM information_schema.tables
                WHERE table_name = ?
                """,
                [TABLE_NAME]
            ).fetchone()[0]

            if table_exists:

                total_records = con.execute(
                    f"""
                    SELECT COUNT(*)
                    FROM {quote_identifier(TABLE_NAME)}
                    """
                ).fetchone()[0]

                if total_records:

                    summary = con.execute(
                        f"""
                        SELECT source_file, COUNT(*) AS records
                        FROM {quote_identifier(TABLE_NAME)}
                        GROUP BY source_file
                        ORDER BY source_file
                        """
                    ).fetchdf()

                    print(
                        "No monthly input files found. "
                        f"Existing database contains {total_records:,} "
                        "records; no rows were changed."
                    )

                    print(summary.to_string(index=False))
                    print(f"\nDuckDB database: {DB_PATH}")

                    return 0

            print(
                "No monthly CSV or Word files found in "
                f"{RAW_DIR}, {PROJECT_DIR}, or {PROJECT_DIR.parent}."
            )

            return 1

        # Read existing source information.
        table_exists = con.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_name = ?
            """,
            [TABLE_NAME]
        ).fetchone()[0]

        if table_exists:

            existing_sources = con.execute(
                f"""
                SELECT DISTINCT source_file
                FROM {quote_identifier(TABLE_NAME)}
                """
            ).fetchall()

            for (source_name,) in existing_sources:

                source_path = Path(source_name)

                docx_match = MONTHLY_DOCX_PATTERN.match(
                    source_path.stem
                )

                if docx_match:
                    docx_by_month.setdefault(
                        int(docx_match.group(1)),
                        source_name
                    )

                csv_match = (
                    STORED_CSV_PATTERN.match(source_path.name)
                    or MONTHLY_CSV_PATTERN.match(source_path.name)
                )

                if csv_match:

                    period = (
                        int(csv_match.group(1)),
                        int(csv_match.group(2))
                    )

                    existing_csv_sources_by_period.setdefault(
                        period,
                        []
                    ).append(source_name)

        print(
            f"Found {len(source_files)} monthly file(s). "
            "Starting load...\n"
        )

        # Load monthly sources.
        for source_path in source_files:

            print(f"Loading: {source_path.name}")

            count = 0

            try:

                replace_sources = []

                csv_month_match = MONTHLY_CSV_PATTERN.match(
                    source_path.name
                )

                if csv_month_match:

                    year = int(csv_month_match.group(1))
                    month = int(csv_month_match.group(2))

                    period = (year, month)

                    replace_sources.extend(
                        existing_csv_sources_by_period.get(
                            period,
                            []
                        )
                    )

                    sequence_number = month_sequence_number(
                        year,
                        month
                    )

                    old_docx = docx_by_month.get(
                        sequence_number
                    )

                    if old_docx is not None:
                        replace_sources.append(old_docx)

                count = load_one_file(
                    con,
                    source_path,
                    replace_sources
                )

                write_run_log(
                    source_path.name,
                    count,
                    "SUCCESS",
                    "Loaded/replaced successfully"
                )

                successes += 1

                print(
                    f"  SUCCESS — {count:,} records\n"
                )

            except Exception as exc:

                failures += 1

                # Do not write raw exception details into logs.
                safe_message = (
                    f"Load failed ({type(exc).__name__}). "
                    "See console output for details."
                )

                write_run_log(
                    source_path.name,
                    count,
                    "FAILED",
                    safe_message
                )

                print(
                    f"  FAILED — {type(exc).__name__}: {exc}\n"
                )

        # Verify final record counts.
        print("Monthly record-count verification:")

        table_exists = con.execute(
            """
            SELECT COUNT(*)
            FROM information_schema.tables
            WHERE table_name = ?
            """,
            [TABLE_NAME]
        ).fetchone()[0]

        if table_exists:

            summary = con.execute(
                f"""
                SELECT source_file, COUNT(*) AS records
                FROM {quote_identifier(TABLE_NAME)}
                GROUP BY source_file
                ORDER BY source_file
                """
            ).fetchdf()

            print(summary.to_string(index=False))

            # Final database privacy verification.
            final_columns = [
                row[1]
                for row in con.execute(
                    f"PRAGMA table_info({quote_identifier(TABLE_NAME)})"
                ).fetchall()
            ]

            leaked_columns = [
                column
                for column in PERSONAL_COLUMNS
                if column in final_columns
            ]

            if leaked_columns:
                raise RuntimeError(
                    "Privacy verification failed. "
                    "Personal columns remain in the database."
                )

            print(
                "\nPRIVACY CHECK PASSED: "
                "No personal columns in DuckDB."
            )

        else:
            print("No target table was created.")

        print(
            f"\nCompleted: {successes} successful, "
            f"{failures} failed."
        )

        print(f"DuckDB database: {DB_PATH}")
        print(f"Run log: {RUN_LOG_PATH}")

    finally:
        con.close()

    return 0 if failures == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
