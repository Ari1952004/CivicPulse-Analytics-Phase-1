
import json

from reject_validator import validate_record


REASON_DESCRIPTIONS = {
    "MISSING_REQ_NO": "Request number is missing",
    "INVALID_RAISED_ON": "Raised timestamp is invalid",
    "INVALID_COMPLETED_ON": "Completion timestamp cannot be parsed",
    "COMPLETED_BEFORE_RAISED": "Completion time earlier than raised"
}

PERSONAL_COLUMNS = {
    "RESIDENT",
    "MOBILE",
    "FLAT"
}


def remove_personal_data(record):
    return {
        key: value
        for key, value in record.items()
        if str(key).strip().upper() not in PERSONAL_COLUMNS
    }


def process_record(
    con,
    record,
    source_filename,
    source_row_number,
    raw_id=None
):
    reason_code = validate_record(record)

    if reason_code is None:
        return None

    reason_description = REASON_DESCRIPTIONS[reason_code]
    req_no = str(record.get("REQ_NO") or "").strip() or None

    safe_record = remove_personal_data(record)

    con.execute(
        """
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
        """,
        [
            raw_id,
            req_no,
            source_filename,
            source_row_number,
            reason_code,
            reason_description,
            json.dumps(safe_record)
        ]
    )

    return reason_code
