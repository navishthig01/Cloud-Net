
from datetime import timedelta

from sqlalchemy.orm import Session

from app.models.models import Anomaly, Incident, LogRecord


def get_anomaly_time(anomaly, log_record):
    """Get anomaly time, falling back to log timestamp."""
    return anomaly.detected_at or log_record.timestamp


def get_container_name(log_record):
    """Identify the container or source associated with a log."""
    return (
        log_record.container_name
        or log_record.source
        or "unknown"
    )


def group_anomalies(anomaly_records, window_minutes=5):
    """Group anomalies from the same container within a time window."""

    window = timedelta(minutes=window_minutes)
    records_by_container = {}

    for anomaly, log_record in anomaly_records:
        container = get_container_name(log_record)
        records_by_container.setdefault(container, []).append(
            (anomaly, log_record)
        )

    grouped_incidents = []

    for container, records in records_by_container.items():
        records.sort(
            key=lambda item: get_anomaly_time(item[0], item[1])
        )

        current_group = []
        group_start_time = None

        for anomaly, log_record in records:
            anomaly_time = get_anomaly_time(anomaly, log_record)

            if not current_group:
                current_group = [(anomaly, log_record)]
                group_start_time = anomaly_time
                continue

            if anomaly_time - group_start_time <= window:
                current_group.append((anomaly, log_record))
            else:
                grouped_incidents.append({
                    "container_name": container,
                    "anomalies": current_group,
                })

                current_group = [(anomaly, log_record)]
                group_start_time = anomaly_time

        if current_group:
            grouped_incidents.append({
                "container_name": container,
                "anomalies": current_group,
            })

    return grouped_incidents


def create_incidents(
    db: Session,
    window_minutes=5,
    anomaly_ids=None,
):
    """
    Create incidents from unassigned anomalies.

    When anomaly_ids is provided, ONLY those anomaly IDs
    are eligible for incident creation.
    """

    query = (
        db.query(Anomaly, LogRecord)
        .join(
            LogRecord,
            Anomaly.log_record_id == LogRecord.id,
        )
        .filter(Anomaly.incident_id.is_(None))
    )

    if anomaly_ids is not None:
        selected_ids = list(set(anomaly_ids))

        if not selected_ids:
            return []

        query = query.filter(Anomaly.id.in_(selected_ids))

    anomaly_records = (
        query
        .order_by(Anomaly.detected_at.asc())
        .all()
    )

    if not anomaly_records:
        print("No matching unassigned anomalies found.")
        return []

    groups = group_anomalies(
        anomaly_records,
        window_minutes,
    )

    created_incidents = []

    try:
        for group in groups:
            anomalies = [
                anomaly
                for anomaly, log_record in group["anomalies"]
            ]

            container = group["container_name"]

            incident = Incident(
                title=f"Anomaly cluster - {container}",
                description=(
                    f"{len(anomalies)} related anomalies "
                    f"detected in container/source '{container}'. "
                    f"Grouping window: {window_minutes} minutes."
                ),
                root_cause=None,
                severity=None,
                status="open",
            )

            db.add(incident)
            db.flush()

            for anomaly in anomalies:
                anomaly.incident_id = incident.id

            created_incidents.append(incident)

        db.commit()

        print(
            f"Successfully created {len(created_incidents)} incidents."
        )

        return created_incidents

    except Exception:
        db.rollback()
        raise
