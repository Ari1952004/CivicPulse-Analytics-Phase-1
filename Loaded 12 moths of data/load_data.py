
"""
12-Month Privacy-Safe Data to DuckDB Loader
-------------------------------------------
Reads monthly CSV files and monthly Word tables.

Privacy:
- RESIDENT, MOBILE and FLAT are removed before accepted
  records are inserted into DuckDB.
- Rejected records are passed to the privacy-safe reject_store.py.
- Existing monthly_data tables are migrated to remove personal columns.
- Run logs do not store personal information.

Idempotency:
- Each row is tagged with source_file.
- Previous accepted and rejected records for the same source are deleted.
- Delete + insert runs inside a transaction.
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


PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from reject_store import process_record


PROJECT_DIR = Path(__file__).resolve().parent
RAW_DIR = PROJECT_DIR / "data" / "raw"
DATABASE_DIR = PROJECT_DIR / "database"
LOG_DIR = PROJECT_DIR / "logs"

DB_PATH = DATABASE_DIR / "analytics.duckdb"
REJECT_SCHEMA_PATH = PROJECT_ROOT / "sql" / "schema.sql"
RUN_LOG_PATH = LOG_DIR / "run_log.csv"

TABLE_NAME = "monthly_data"

MONTHLY_CSV_PATTERN = re.compile(
    r"^AEFS_requests_\d{4}_(\d{2})\.csv$",
    re.IGNORECASE,
)

MONTHLY_DOCX_PATTERN = re.compile(
    r"^(\d+)\s*month\b",
    re.IGNORECASE,
)

WORD_NAMESPACE = (
    "{http://schemas.openxmlformats.org/"
    "wordprocessingml/2006/main}"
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

PERSONAL_COLUMNS = {
    "RESIDENT",
    "MOBILE",
    "FLAT",
}

SAFE_COLUMNS = [
    column
    for column in EXPECTED_COLUMNS
    if column not in PERSONAL_COLUMNS
]

STORAGE_COLUMNS = SAFE_COLUMNS + ["source_file"]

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
    """Write a run log without personal information."""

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


def initialize_rejects_table(con):
    """Create the rejects table if it does not exist."""

    schema_sql = REJECT_SCHEMA_PATH.read_text(
        encoding="utf-8-sig"
    )

    con.execute(schema_sql)

    print("Rejects table initialized successfully.")


def read_monthly_docx(docx_path):
    """Read a monthly Word table using the fixed 11-column schema."""

    with ZipFile(docx_path) as document:
        document_xml = document.read(
            "word/document.xml"
        )

    root = ET.fromstring(document_xml)

    tables = root.findall(
        ".//w:tbl",
        WORD_NAMESPACES
    )

    if len(tables) != 1:
        raise ValueError(
            f"Expected exactly one data table in "
            f"{docx_path.name}; found {len(tables)}."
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

            text = "".join(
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

            values.append(text)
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


def ensure_safe_monthly_table(con, incoming_month):
    """
    Create or migrate monthly_data so it contains
    only non-personal columns and source_file.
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

        con.execute(
            f"""
            CREATE TABLE {quote_identifier(TABLE_NAME)} AS
            SELECT * FROM incoming_month
            WHERE 1 = 0
            """
        )

        return

    existing_columns = [
        row[1]
        for row in con.execute(
            f"PRAGMA table_info({quote_identifier(TABLE_NAME)})"
        ).fetchall()
    ]

    missing_columns = [
        column
        for column in STORAGE_COLUMNS
        if column not in existing_columns
    ]

    if missing_columns:
        raise ValueError(
            "Existing monthly_data table is missing required "
            f"columns: {missing_columns}"
        )

    personal_columns_found = [
        column
        for column in existing_columns
        if column.strip().upper() in PERSONAL_COLUMNS
    ]

    if personal_columns_found:

        print(
            "Personal columns found in existing monthly_data. "
            "Migrating to privacy-safe schema..."
        )

        temporary_table = "monthly_data_privacy_migration"

        con.execute(
            f"DROP TABLE IF EXISTS "
            f"{quote_identifier(temporary_table)}"
        )

        safe_projection = ", ".join(
            quote_identifier(column)
            for column in STORAGE_COLUMNS
        )

        con.execute(
            f"""
            CREATE TABLE {quote_identifier(temporary_table)} AS
            SELECT {safe_projection}
            FROM {quote_identifier(TABLE_NAME)}
            """
        )

        con.execute(
            f"DROP TABLE {quote_identifier(TABLE_NAME)}"
        )

        con.execute(
            f"""
            ALTER TABLE {quote_identifier(temporary_table)}
            RENAME TO {quote_identifier(TABLE_NAME)}
            """
        )

        print("Existing table migrated successfully.")

    final_columns = [
        row[1]
        for row in con.execute(
            f"PRAGMA table_info({quote_identifier(TABLE_NAME)})"
        ).fetchall()
    ]

    if final_columns != STORAGE_COLUMNS:
        raise ValueError(
            "monthly_data schema does not match the privacy-safe "
            f"schema. Expected: {STORAGE_COLUMNS}; "
            f"Found: {final_columns}"
        )


def load_one_file(con, source_path, replace_sources=()):
    """Validate and atomically replace accepted and rejected records."""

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
            f"Missing required columns: {missing_columns}"
        )

    # Keep all input columns temporarily for validation.
    df = df[EXPECTED_COLUMNS].copy()

    record_count = len(df)

    # Original records are used only for validation.
    # reject_store.py removes personal fields before storing rejects.
    original_records = df.to_dict(
        orient="records"
    )

    # Remove personal columns before accepted database insertion.
    incoming_df = df[SAFE_COLUMNS].copy()

    incoming_df["source_file"] = source_name

    accepted_rows = []
    rejected_count = 0

    con.register(
        "incoming_month",
        incoming_df
    )

    try:

        ensure_safe_monthly_table(
            con,
            incoming_df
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

            # Delete previous accepted records.
            con.execute(
                f"""
                DELETE FROM {quote_identifier(TABLE_NAME)}
                WHERE source_file IN ({placeholders})
                """,
                source_names
            )

            # Delete previous rejected records.
            con.execute(
                f"""
                DELETE FROM rejects
                WHERE source_filename IN ({placeholders})
                """,
                source_names
            )

            # Validate every original record.
            for row_number, record in enumerate(
                original_records,
                start=2
            ):

                reason_code = process_record(
                    con,
                    record,
                    source_name,
                    row_number
                )

                if reason_code is None:

                    # Store only non-personal fields.
                    accepted_record = {
                        column: record.get(column)
                        for column in SAFE_COLUMNS
                    }

                    accepted_record["source_file"] = (
                        source_name
                    )

                    accepted_rows.append(
                        accepted_record
                    )

                else:

                    rejected_count += 1

            accepted_df = pd.DataFrame(
                accepted_rows,
                columns=STORAGE_COLUMNS
            )

            con.register(
                "accepted_month",
                accepted_df
            )

            try:

                con.execute(
                    f"""
                    INSERT INTO {quote_identifier(TABLE_NAME)}
                    SELECT * FROM accepted_month
                    """
                )

            finally:

                con.unregister(
                    "accepted_month"
                )

            con.execute("COMMIT")

        except Exception:

            con.execute("ROLLBACK")
            raise

    finally:

        con.unregister(
            "incoming_month"
        )

    accepted_count = len(accepted_rows)

    print(
        f"  Accepted: {accepted_count:,} | "
        f"Rejected: {rejected_count:,}"
    )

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

    csv_files = [
        path
        for path in RAW_DIR.glob("*.csv")
        if "target" not in path.stem.casefold()
    ]

    root_monthly_csv_files = [
        path
        for path in PROJECT_DIR.glob("*.csv")
        if MONTHLY_CSV_PATTERN.match(path.name)
    ]

    csv_files.extend(
        root_monthly_csv_files
    )

    csv_months = {
        int(
            MONTHLY_CSV_PATTERN.match(path.name).group(1)
        )
        for path in csv_files
        if MONTHLY_CSV_PATTERN.match(path.name)
    }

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

    if not source_files:

        print(
            f"No monthly CSV or Word files found in: "
            f"{RAW_DIR} or {PROJECT_DIR}"
        )

        print(
            "Add monthly CSV files to data/raw/ "
            "or monthly Word files to this folder."
        )

        return 1

    con = duckdb.connect(
        str(DB_PATH)
    )

    successes = 0
    failures = 0

    try:

        initialize_rejects_table(con)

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

                match = MONTHLY_DOCX_PATTERN.match(
                    Path(source_name).stem
                )

                if match:
                    docx_by_month.setdefault(
                        int(match.group(1)),
                        source_name
                    )

        print(
            f"Found {len(source_files)} monthly file(s). "
            "Starting load...\n"
        )

        for source_path in source_files:

            print(
                f"Loading: {source_path.name}"
            )

            count = 0

            try:

                replace_sources = []

                csv_month_match = MONTHLY_CSV_PATTERN.match(
                    source_path.name
                )

                if csv_month_match:

                    old_docx = docx_by_month.get(
                        int(csv_month_match.group(1))
                    )

                    if old_docx is not None:
                        replace_sources.append(
                            old_docx
                        )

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
                    f"  SUCCESS - {count:,} records\n"
                )

            except Exception as exc:

                failures += 1

                # Do not put raw record values in the run log.
                safe_error_message = (
                    f"Load failed: {type(exc).__name__}"
                )

                write_run_log(
                    source_path.name,
                    count,
                    "FAILED",
                    safe_error_message
                )

                print(
                    f"  FAILED - {type(exc).__name__}\n"
                )

        print(
            "Monthly record-count verification:"
        )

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

            print(
                summary.to_string(index=False)
            )

        else:

            print(
                "No target table was created."
            )

        # Final privacy verification.
        final_columns = [
            row[1]
            for row in con.execute(
                f"PRAGMA table_info({quote_identifier(TABLE_NAME)})"
            ).fetchall()
        ]

        personal_columns_found = [
            column
            for column in final_columns
            if column.strip().upper() in PERSONAL_COLUMNS
        ]

        if personal_columns_found:
            raise RuntimeError(
                "Privacy check failed: personal columns "
                "exist in monthly_data."
            )

        print(
            "\nDatabase privacy check: PASSED"
        )

        print(
            f"\nCompleted: {successes} successful, "
            f"{failures} failed."
        )

        print(
            f"DuckDB database: {DB_PATH}"
        )

        print(
            f"Run log: {RUN_LOG_PATH}"
        )

    finally:

        con.close()

    return 0 if failures == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
