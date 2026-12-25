
from datetime import datetime, timezone, timedelta

from app.db.database import SessionLocal
from app.models.models import LogRecord, Anomaly, Incident
from app.services.incident_management.incident_manager import process_incidents


def run_test():
    db = SessionLocal()

    test_log_ids = []
    test_anomaly_ids = []
    test_incident_ids = []

    try:
        test_time = datetime.now(timezone.utc)

        # 1. Create temporary log records
        log1 = LogRecord(
            timestamp=test_time,
            source="cloud-net-test",
            container_name="test-database-container",
            level="ERROR",
            message="Database connection failed",
            parsed_template="Database connection failed",
            event_id="TEST_E1",
            raw_metadata={"test_run": True},
        )

        log2 = LogRecord(
            timestamp=test_time + timedelta(seconds=30),
            source="cloud-net-test",
            container_name="test-database-container",
            level="ERROR",
            message="Could not connect to database",
            parsed_template="Could not connect to database",
            event_id="TEST_E2",
            raw_metadata={"test_run": True},
        )

        db.add_all([log1, log2])
        db.flush()

        test_log_ids = [log1.id, log2.id]

        # 2. Create anomalies
        anomaly1 = Anomaly(
            log_record_id=log1.id,
            anomaly_score=0.90,
            detection_model="TEST_MODEL",
            severity="High",
            description="Test database anomaly",
            detected_at=test_time,
        )

        anomaly2 = Anomaly(
            log_record_id=log2.id,
            anomaly_score=0.95,
            detection_model="TEST_MODEL",
            severity="High",
            description="Test database anomaly",
            detected_at=test_time + timedelta(seconds=30),
        )

        db.add_all([anomaly1, anomaly2])
        db.flush()

        test_anomaly_ids = [anomaly1.id, anomaly2.id]

        # 3. Process anomalies
        result = process_incidents(db, window_minutes=5)

        print("\nIncident processing result:")
        print(result)

        # 4. Verify incident creation
        assert result["status"] == "success"
        assert result["created_incidents"] == 1

        incident_result = result["incidents"][0]
        test_incident_ids = [incident_result["incident_id"]]

        assert incident_result["anomaly_count"] == 2

        # 5. Verify Root Cause Analysis
        assert (
            incident_result["root_cause"]
            == "Database Connectivity Failure"
        )

        # 6. Verify severity
        assert incident_result["severity"] == "Medium"

        # 7. Verify anomaly-to-incident linking
        linked_count = (
            db.query(Anomaly)
            .filter(
                Anomaly.id.in_(test_anomaly_ids),
                Anomaly.incident_id == test_incident_ids[0],
            )
            .count()
        )

        assert linked_count == 2

        print("\nAll integration assertions passed!")

    finally:
        # 8. Remove only temporary test records
        try:
            db.rollback()

            if test_anomaly_ids:
                db.query(Anomaly).filter(
                    Anomaly.id.in_(test_anomaly_ids)
                ).delete(synchronize_session=False)

            if test_incident_ids:
                db.query(Incident).filter(
                    Incident.id.in_(test_incident_ids)
                ).delete(synchronize_session=False)

            if test_log_ids:
                db.query(LogRecord).filter(
                    LogRecord.id.in_(test_log_ids)
                ).delete(synchronize_session=False)

            db.commit()
            print("Temporary test records cleaned up.")

        except Exception:
            db.rollback()
            print("Cleanup failed. Please inspect the database.")
            raise

        finally:
            db.close()


if __name__ == "__main__":
    run_test()
