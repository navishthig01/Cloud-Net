
import re
from datetime import datetime


# Convert log levels into numbers
LOG_LEVEL_MAP = {
    "DEBUG": 1,
    "INFO": 2,
    "WARNING": 3,
    "WARN": 3,
    "ERROR": 4,
    "CRITICAL": 5
}


def extract_entity_id(record: dict) -> str | None:
    """
    Extract the entity identifier used to group related logs.

    HDFS logs are grouped by Block ID.
    OpenStack logs are grouped by Instance ID.
    """

    message = record["raw_message"]

    if record["dataset"] == "HDFS":
       match = re.search(r"\b(blk_-?\d+)\b", message)

    elif record["dataset"] == "OpenStack":
        match = re.search(
            r"\[instance:\s*([a-f0-9-]{36})\]",
            message,
            re.IGNORECASE
        )

    else:
        return None

    return match.group(1) if match else None


def extract_time_features(timestamp: str | None) -> dict:
    """Extract useful numerical features from a timestamp."""

    if not timestamp:
        return {
            "hour": 0,
            "minute": 0,
            "day_of_week": 0
        }

    try:
        if len(timestamp.split()[0]) == 6:
            log_time = datetime.strptime(
                timestamp,
                "%y%m%d %H%M%S"
            )
        else:
            log_time = datetime.strptime(
                timestamp,
                "%Y-%m-%d %H:%M:%S.%f"
            )

        return {
            "hour": log_time.hour,
            "minute": log_time.minute,
            "day_of_week": log_time.weekday()
        }

    except ValueError:
        return {
            "hour": 0,
            "minute": 0,
            "day_of_week": 0
        }


def extract_features(record: dict, parsed_log: dict) -> dict:
    """Convert one parsed log record into ML-friendly features."""

    message = parsed_log["message"]
    level = parsed_log["level"]

    time_features = extract_time_features(
        parsed_log["timestamp"]
    )

    return {
        "dataset": record["dataset"],
        "entity_id": extract_entity_id(record),
        "event_id": parsed_log["event_id"],
        "log_level": LOG_LEVEL_MAP.get(level, 0),
        "message_length": len(message),
        "has_error_keyword": int(
            any(
                word in message.lower()
                for word in ["error", "failed", "failure", "exception"]
            )
        ),
        **time_features
    }
