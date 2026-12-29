import hashlib
import hmac
import os
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.log_processing.drain_parser import DrainLogParser
from app.services.log_processing.live_log_storage import (
    save_live_logs_to_database,
)
from app.services.log_processing.live_anomaly_detector import (
    save_live_anomaly,
)
from app.services.incident_management.incident_manager import (
    process_incidents,
)

router = APIRouter()
parser = DrainLogParser()


class ExternalLogEvent(BaseModel):
    message: str = Field(min_length=1, max_length=20000)
    timestamp: datetime | None = None
    source: str = Field(default="external", max_length=100)
    container_name: str | None = Field(default=None, max_length=255)
    level: str | None = Field(default="INFO", max_length=50)
    event_id: str | None = Field(default=None, max_length=255)
    raw_metadata: dict | None = None


class ExternalLogBatch(BaseModel):
    logs: list[ExternalLogEvent] = Field(min_length=1, max_length=500)


def verify_ingestion_token(token: str | None):
    expected_token = os.getenv("LOG_INGEST_TOKEN")

    if not expected_token:
        raise HTTPException(
            status_code=503,
            detail="Log ingestion is not configured.",
        )

    if not token or not hmac.compare_digest(token, expected_token):
        raise HTTPException(
            status_code=401,
            detail="Invalid ingestion token.",
        )


@router.post("/api/logs/ingest")
def ingest_external_logs(
    batch: ExternalLogBatch,
    x_log_ingest_token: str | None = Header(default=None),
    db: Session = Depends(get_db),
):
    verify_ingestion_token(x_log_ingest_token)

    records = []

    for item in batch.logs:
        timestamp = item.timestamp or datetime.now(timezone.utc)
        parsed = parser.parse_message(item.message)

        identity = (
            f"{item.source}|{item.container_name or ''}|{item.event_id}"
            if item.event_id
            else f"{item.source}|{item.container_name or ''}|"
                 f"{timestamp.isoformat()}|{item.message}"
        )

        generated_id = (
            "external:"
            + hashlib.sha256(identity.encode("utf-8")).hexdigest()
        )

        records.append({
            "timestamp": timestamp,
            "source": item.source,
            "container_name": item.container_name,
            "level": (item.level or "INFO").upper(),
            "message": item.message,
            "parsed_template": parsed["template"],
            "event_id": generated_id,
            "raw_metadata": {
                "origin": "external_agent",
                "agent_event_id": item.event_id,
                **(item.raw_metadata or {}),
            },
        })

    try:
        storage_result = save_live_logs_to_database(db, records)

        saved_anomalies = []
        detected_count = 0
        anomaly_ids = []

        for record, saved_record in zip(
            records,
            storage_result["saved_records"],
        ):
            log_record_id = saved_record["log_record_id"]

            anomaly_result = save_live_anomaly(
                db,
                record,
                log_record_id,
            )

            if anomaly_result["detected"]:
                detected_count += 1

            if anomaly_result["saved"]:
                saved_anomalies.append(anomaly_result)

                anomaly_id = (
                    anomaly_result.get("anomaly_id")
                    or anomaly_result.get("id")
                )

                if anomaly_id is not None:
                    anomaly_ids.append(anomaly_id)

        incident_result = {
            "success": True,
            "created_incidents": 0,
            "incidents": [],
            "message": "No new anomalies to process.",
        }

        if anomaly_ids:
            incident_result = process_incidents(
                db,
                window_minutes=5,
                anomaly_ids=anomaly_ids,
            )

        db.commit()

        return {
            "status": "success",
            "received": len(records),
            "saved": storage_result["saved"],
            "duplicates": storage_result["duplicates"],
            "anomalies_detected": detected_count,
            "anomalies_saved": len(saved_anomalies),
            "anomalies": saved_anomalies,
            "incident_processing": incident_result,
        }

    except Exception:
        db.rollback()
        raise