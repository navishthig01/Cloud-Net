
from sqlalchemy.orm import Session

from app.models.models import Anomaly, Incident, LogRecord

from app.services.incident_management.incident_grouping import (
    create_incidents,
)

from app.services.incident_management.root_cause_analysis import (
    analyze_root_cause,
)

from app.services.incident_management.severity_calculation import (
    calculate_severity,
)


def process_incidents(
    db: Session,
    window_minutes: int = 5,
    anomaly_ids=None,
):
    """
    Process selected or all unassigned anomalies.

    If anomaly_ids is provided, only those IDs are processed.
    Existing callers without anomaly_ids retain previous behavior.
    """

    try:
        query = db.query(Anomaly.id).filter(
            Anomaly.incident_id.is_(None)
        )

        if anomaly_ids is not None:
            selected_ids = list(set(anomaly_ids))

            if not selected_ids:
                return {
                    "success": True,
                    "message": "No anomaly IDs provided.",
                    "created_incidents": 0,
                    "incidents": [],
                }

            query = query.filter(Anomaly.id.in_(selected_ids))

        unassigned_ids = [
            row[0] for row in query.all()
        ]

        if not unassigned_ids:
            return {
                "success": True,
                "message": "No matching unassigned anomalies found.",
                "created_incidents": 0,
                "incidents": [],
            }

        # Create incidents ONLY for selected anomaly IDs.
        create_incidents(
            db,
            window_minutes=window_minutes,
            anomaly_ids=unassigned_ids,
        )

        linked_rows = (
            db.query(Anomaly.incident_id)
            .filter(
                Anomaly.id.in_(unassigned_ids),
                Anomaly.incident_id.isnot(None),
            )
            .distinct()
            .all()
        )

        incident_ids = [
            row[0] for row in linked_rows
        ]

        if not incident_ids:
            return {
                "success": True,
                "message": "No incidents were created.",
                "created_incidents": 0,
                "incidents": [],
            }

        incidents = (
            db.query(Incident)
            .filter(Incident.id.in_(incident_ids))
            .order_by(Incident.id.asc())
            .all()
        )

        processed_incidents = []

        for incident in incidents:
            anomalies = (
                db.query(Anomaly)
                .filter(
                    Anomaly.incident_id == incident.id
                )
                .all()
            )

            log_record_ids = [
                anomaly.log_record_id
                for anomaly in anomalies
                if anomaly.log_record_id is not None
            ]

            log_records = []

            if log_record_ids:
                log_records = (
                    db.query(LogRecord)
                    .filter(
                        LogRecord.id.in_(log_record_ids)
                    )
                    .all()
                )

            log_messages = [
                record.message
                for record in log_records
                if record.message
            ]

            rca_result = analyze_root_cause(log_messages)

            root_cause = rca_result.get(
                "root_cause", "Undetermined"
            )

            explanation = rca_result.get(
                "explanation", ""
            )

            confidence = rca_result.get(
                "confidence", 0.0
            )

            evidence = rca_result.get(
                "evidence", []
            )

            severity = calculate_severity(
                anomalies,
                log_records,
            )

            incident.root_cause = root_cause
            incident.severity = severity
            incident.status = "open"

            if not incident.title:
                incident.title = (
                    f"{root_cause} - Incident #{incident.id}"
                )

            if explanation:
                incident.description = explanation

            container_names = list({
                record.container_name
                for record in log_records
                if record.container_name
            })

            processed_incidents.append({
                "incident_id": incident.id,
                "title": incident.title,
                "container_name": (
                    container_names[0]
                    if container_names
                    else "Unknown"
                ),
                "anomaly_count": len(anomalies),
                "root_cause": root_cause,
                "explanation": explanation,
                "confidence": confidence,
                "evidence": evidence,
                "severity": severity,
                "status": incident.status,
            })

        db.commit()

        return {
            "success": True,
            "message": "Incident processing completed successfully.",
            "created_incidents": len(processed_incidents),
            "incidents": processed_incidents,
        }

    except Exception:
        db.rollback()
        raise
