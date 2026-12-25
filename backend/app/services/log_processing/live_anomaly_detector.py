
import re

from sqlalchemy.orm import Session

from app.models.models import Anomaly, LogRecord


DETECTION_MODEL = "Live Rule-Based Detection"


def detect_live_anomaly(record: dict):
    """
    Detect suspicious Docker HTTP access logs and error-level logs.

    This is rule-based detection, not an ML prediction.
    """

    level = (record.get("level") or "").upper()
    message = record.get("message") or ""

    http_match = re.search(
        r'"(?:GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS)\s+[^"]+"\s+(\d{3})',
        message,
        re.IGNORECASE,
    )

    status_code = (
        int(http_match.group(1))
        if http_match
        else None
    )

    if level == "CRITICAL":
        return {
            "score": 1.0,
            "severity": "Critical",
            "description": "Critical-level Docker log detected.",
        }

    if level == "ERROR":
        return {
            "score": 0.90,
            "severity": "High",
            "description": "Error-level Docker log detected.",
        }

    if status_code is not None and status_code >= 500:
        return {
            "score": 0.90,
            "severity": "High",
            "description": (
                f"HTTP {status_code} server error detected "
                "in Docker access log."
            ),
        }

    return None


def save_live_anomaly(
    db: Session,
    record: dict,
    log_record_id: int,
):
    """
    Save a detected live anomaly without duplicating existing records.
    """

    detection = detect_live_anomaly(record)

    if detection is None:
        return {
            "detected": False,
            "saved": False,
            "reason": "No anomaly rule matched.",
        }

    event_id = record.get("event_id")

    if event_id:
        existing = (
            db.query(Anomaly.id)
            .join(
                LogRecord,
                Anomaly.log_record_id == LogRecord.id,
            )
            .filter(LogRecord.event_id == event_id)
            .filter(Anomaly.detection_model == DETECTION_MODEL)
            .first()
        )

        if existing:
            return {
                "detected": True,
                "saved": False,
                "reason": "Anomaly already exists.",
            }

    anomaly = Anomaly(
        log_record_id=log_record_id,
        anomaly_score=detection["score"],
        detection_model=DETECTION_MODEL,
        severity=detection["severity"],
        description=detection["description"],
    )

    db.add(anomaly)
    db.flush()

    return {
        "detected": True,
        "saved": True,
        "anomaly_id": anomaly.id,
        "severity": detection["severity"],
        "detection_model": DETECTION_MODEL,
        "description": detection["description"],
    }
