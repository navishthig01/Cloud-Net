
from datetime import datetime

from app.db.database import SessionLocal
from app.models.models import (
    HealingAction,
    HealthCheck,
    SystemSetting
)

from app.services.docker_manager.healing_engine import (
    recover_container
)

from app.services.docker_manager.health_monitor import (
    check_application_health
)


def execute_and_record_recovery(
    container_name: str,
    incident_id: int | None = None
):
    """
    Execute container recovery and save its result
    and optional health verification in PostgreSQL.
    """

    started_at = datetime.now()

    try:
        recovery_result = recover_container(container_name)

    except Exception as error:
        recovery_result = {
            "success": False,
            "message": str(error)
        }

    finished_at = datetime.now()

    message = recovery_result.get("message", "")

    # Determine recovery status
    if recovery_result.get("success"):
        if (
            "already healthy" in message.lower()
            or "skipped" in message.lower()
        ):
            action_status = "skipped"
        else:
            action_status = "success"
    else:
        action_status = "failed"

    health_checks_enabled = recovery_result.get(
        "health_checks_enabled",
        True
    )

    health_result = recovery_result.get("health")

    db = SessionLocal()

    try:
        # Read the current health-check preference
        settings = db.query(SystemSetting).filter(
            SystemSetting.id == 1
        ).first()

        if settings is not None:
            health_checks_enabled = (
                settings.health_checks_enabled
            )

        # Only perform health verification when enabled
        if health_checks_enabled and health_result is None:
            health_result = check_application_health(
                container_name
            )

        # Save healing action
        healing_action = HealingAction(
            incident_id=incident_id,
            container_name=container_name,
            action_type="restart_container",
            status=action_status,
            details=recovery_result,
            started_at=started_at,
            finished_at=finished_at
        )

        db.add(healing_action)
        db.flush()

        health_check_id = None
        health_status = "skipped"

        # Save health verification only when enabled
        if health_checks_enabled and health_result is not None:

            is_healthy = health_result.get(
                "is_healthy",
                False
            )

            health_check = HealthCheck(
                healing_action_id=healing_action.id,
                container_name=container_name,
                is_healthy=is_healthy,
                status=(
                    "healthy" if is_healthy else "unhealthy"
                ),
                details=health_result
            )

            db.add(health_check)
            db.flush()

            health_check_id = health_check.id
            health_status = health_check.status

        db.commit()

        return {
            "recovery": recovery_result,
            "database": {
                "healing_action_id": healing_action.id,
                "health_check_id": health_check_id,
                "action_status": action_status,
                "health_status": health_status
            }
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
