
from sqlalchemy.orm import Session

from app.models.models import LogRecord


def save_live_logs_to_database(
    db: Session,
    records: list[dict],
) -> dict:
    """Save Docker logs and return their database record IDs."""

    if not records:
        return {
            "saved": 0,
            "duplicates": 0,
            "saved_records": [],
        }

    saved = 0
    duplicates = 0
    saved_records = []

    try:
        for record in records:
            event_id = record.get("event_id")

            existing = None

            if event_id:
                existing = (
                    db.query(LogRecord)
                    .filter(LogRecord.event_id == event_id)
                    .first()
                )

            if existing:
                duplicates += 1
                saved_records.append({
                    "event_id": event_id,
                    "log_record_id": existing.id,
                    "duplicate": True,
                })
                continue

            log_record = LogRecord(
                timestamp=record.get("timestamp"),
                source=record.get("source", "docker_live"),
                container_name=record.get("container_name"),
                level=record.get("level"),
                message=record["message"],
                parsed_template=record.get("parsed_template"),
                event_id=event_id,
                raw_metadata=record.get("raw_metadata"),
            )

            db.add(log_record)
            db.flush()

            saved += 1

            saved_records.append({
                "event_id": event_id,
                "log_record_id": log_record.id,
                "duplicate": False,
            })

        db.commit()

        return {
            "saved": saved,
            "duplicates": duplicates,
            "saved_records": saved_records,
        }

    except Exception:
        db.rollback()
        raise
