
from datetime import datetime, timezone

from app.db.database import SessionLocal
from app.models.models import LogRecord, Anomaly
from app.services.log_processing.live_anomaly_detector import (
    save_live_anomaly,
)

db = SessionLocal()

try:
    record = {
        "timestamp": datetime.now(timezone.utc),
        "source": "docker_live",
        "container_name": "cloud-net-test",
        "level": "ERROR",
        "message": "ERROR: Test database connection failure",
        "parsed_template": "Test database connection failure",
        "event_id": "manual_test_live_anomaly_001",
        "raw_metadata": {"dataset": "DockerLiveTest"},
    }

    log_record = LogRecord(**record)
    db.add(log_record)
    db.commit()
    db.refresh(log_record)

    print("Log saved. ID:", log_record.id)

    result = save_live_anomaly(
        db,
        record,
        log_record.id,
    )

    db.commit()

    print("Anomaly result:", result)

    saved_anomaly = (
        db.query(Anomaly)
        .filter(Anomaly.log_record_id == log_record.id)
        .first()
    )

    print("Database verification:")

    if saved_anomaly:
        print("Anomaly ID:", saved_anomaly.id)
        print("Severity:", saved_anomaly.severity)
        print("Detection model:", saved_anomaly.detection_model)
        print("SUCCESS: Live anomaly saved in PostgreSQL.")
    else:
        print("FAILED: Anomaly not found.")

except Exception:
    db.rollback()
    raise

finally:
    db.close()
