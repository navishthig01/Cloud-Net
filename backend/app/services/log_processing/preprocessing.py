
import re
from datetime import datetime


def clean_log_message(message: str) -> str:
    """Remove unnecessary whitespace from a log message."""

    return re.sub(r"\s+", " ", message).strip()


def extract_hdfs_fields(message: str) -> dict:
    """Extract basic fields from an HDFS log line."""

    pattern = (
        r"^(\d{6})\s+(\d{6})\s+(\d+)\s+"
        r"(\w+)\s+([^:]+):\s*(.*)$"
    )

    match = re.match(pattern, message)

    if not match:
        return {
            "timestamp": None,
            "process_id": None,
            "level": None,
            "component": None,
            "message": clean_log_message(message)
        }

    date, time, process_id, level, component, content = match.groups()

    return {
        "timestamp": f"{date} {time}",
        "process_id": process_id,
        "level": level,
        "component": component.strip(),
        "message": clean_log_message(content)
    }


def extract_openstack_fields(message: str) -> dict:
    """Extract basic fields from an OpenStack log line."""

    pattern = (
        r"^(\S+)\s+"
        r"(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2}\.\d+)\s+"
        r"(\d+)\s+(\w+)\s+(\S+)\s+"
        r"(?:\[[^\]]*\]\s*)?(.*)$"
    )

    match = re.match(pattern, message)

    if not match:
        return {
            "timestamp": None,
            "process_id": None,
            "level": None,
            "component": None,
            "message": clean_log_message(message)
        }

    log_file, timestamp, process_id, level, component, content = match.groups()

    return {
        "log_file": log_file,
        "timestamp": timestamp,
        "process_id": process_id,
        "level": level,
        "component": component,
        "message": clean_log_message(content)
    }


def preprocess_record(record: dict) -> dict:
    """Preprocess one ingested log record."""

    raw_message = record["raw_message"]

    if record["dataset"] == "HDFS":
        parsed = extract_hdfs_fields(raw_message)
    elif record["dataset"] == "OpenStack":
        parsed = extract_openstack_fields(raw_message)
    else:
        raise ValueError("Unsupported dataset")

    return {**record, **parsed}
