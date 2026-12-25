
import time
from datetime import datetime, timedelta

from app.db.database import SessionLocal
from app.models.models import SystemSetting, HealingAction

from app.services.docker_manager.container_manager import (
    get_container_status,
    restart_container
)

from app.services.docker_manager.health_monitor import (
    check_application_health
)


DEFAULT_MAX_ATTEMPTS = 2
DEFAULT_COOLDOWN_SECONDS = 60


def get_recovery_settings():
    """Read recovery preferences from PostgreSQL."""

    db = SessionLocal()

    try:
        settings = db.query(SystemSetting).filter(
            SystemSetting.id == 1
        ).first()

        if settings is None:
            return {
                "auto_healing_enabled": True,
                "health_checks_enabled": True,
                "max_recovery_attempts": DEFAULT_MAX_ATTEMPTS,
                "cooldown_seconds": DEFAULT_COOLDOWN_SECONDS
            }

        max_attempts = settings.max_recovery_attempts
        cooldown_seconds = settings.cooldown_seconds

        if not 1 <= max_attempts <= 2:
            raise ValueError(
                "Invalid maximum recovery attempts setting."
            )

        if cooldown_seconds < 60:
            raise ValueError(
                "Invalid recovery cooldown setting."
            )

        return {
            "auto_healing_enabled": settings.auto_healing_enabled,
            "health_checks_enabled": settings.health_checks_enabled,
            "max_recovery_attempts": max_attempts,
            "cooldown_seconds": cooldown_seconds
        }

    finally:
        db.close()


def get_persistent_recovery_attempts(
    container_name: str,
    cooldown_seconds: int
):
    """
    Read actual restart attempts from PostgreSQL.

    Only records representing an executed restart attempt
    are counted. Skipped and unrelated failures are ignored.
    """

    db = SessionLocal()

    try:
        cutoff_time = datetime.now() - timedelta(
            seconds=cooldown_seconds
        )

        actions = db.query(HealingAction).filter(
            HealingAction.container_name == container_name,
            HealingAction.action_type == "restart_container",
            HealingAction.started_at >= cutoff_time
        ).order_by(
            HealingAction.started_at.asc()
        ).all()

        attempts = []

        for action in actions:
            details = action.details or {}

            if not isinstance(details, dict):
                continue

            message = details.get("message", "")

            actual_attempt = (
                "restart" in details
                or message.startswith("Container restart failed:")
            )

            if actual_attempt:
                attempts.append(action.started_at)

        return attempts

    finally:
        db.close()


def recover_container(container_name: str, timeout: int = 30):
    """
    Safely restart an approved stopped container.

    Recovery policy is loaded from PostgreSQL.
    Recovery attempts and cooldown are also persistent.
    """

    if timeout <= 0:
        raise ValueError("Recovery timeout must be positive.")

    # Step 1: Verify container authorization and status
    container_info = get_container_status(container_name)

    # Step 2: Read settings from PostgreSQL
    try:
        settings = get_recovery_settings()

    except Exception as error:
        return {
            "success": False,
            "message": (
                f"Could not load recovery settings. "
                f"Recovery stopped: {str(error)}"
            )
        }

    health_checks_enabled = settings["health_checks_enabled"]

    # Step 3: Handle already-running container
    if container_info["running"]:

        if not health_checks_enabled:
            return {
                "success": True,
                "message": (
                    "Container is running. Health verification "
                    "skipped because health checks are disabled."
                ),
                "health_checks_enabled": False
            }

        health = check_application_health(container_name)

        if health["is_healthy"]:
            return {
                "success": True,
                "message": (
                    "Container is already healthy. No recovery needed."
                ),
                "health": health,
                "health_checks_enabled": True
            }

        return {
            "success": False,
            "message": (
                "Container is running but application is unhealthy. "
                "Automatic restart skipped."
            ),
            "container": container_info,
            "health": health,
            "health_checks_enabled": True
        }

    # Step 4: Only exited or created containers are eligible
    if container_info["status"] not in ("exited", "created"):
        return {
            "success": False,
            "message": (
                "Container state is not approved for automatic recovery."
            ),
            "container": container_info
        }

    # Step 5: Check automatic healing setting
    if not settings["auto_healing_enabled"]:
        return {
            "success": False,
            "message": (
                "Automatic healing is disabled in system settings."
            ),
            "container": container_info
        }

    max_attempts = settings["max_recovery_attempts"]
    cooldown_seconds = settings["cooldown_seconds"]

    # Step 6: Enforce persistent retry limit and cooldown
    try:
        previous_attempts = get_persistent_recovery_attempts(
            container_name,
            cooldown_seconds
        )

    except Exception as error:
        return {
            "success": False,
            "message": (
                f"Could not check recovery history. "
                f"Recovery stopped: {str(error)}"
            )
        }

    if len(previous_attempts) >= max_attempts:

        latest_attempt = previous_attempts[-1]

        elapsed = (
            datetime.now() - latest_attempt
        ).total_seconds()

        if elapsed < cooldown_seconds:
            remaining = int(
                cooldown_seconds - elapsed
            ) + 1

            return {
                "success": False,
                "message": "Recovery cooldown is active.",
                "attempts": len(previous_attempts),
                "retry_after_seconds": remaining
            }

    # Step 7: Restart the approved container
    try:
        restart_result = restart_container(container_name)

    except Exception as error:
        return {
            "success": False,
            "message": (
                f"Container restart failed: {str(error)}"
            ),
            "attempts": len(previous_attempts) + 1
        }

    # Step 8: If health checks are disabled, do not perform them
    if not health_checks_enabled:
        return {
            "success": restart_result["status"] == "running",
            "message": (
                "Container restarted. Health verification skipped "
                "because health checks are disabled."
            ),
            "attempts": len(previous_attempts) + 1,
            "restart": restart_result,
            "health_checks_enabled": False
        }

    # Step 9: Verify application health
    start_time = time.monotonic()

    while time.monotonic() - start_time < timeout:

        health = check_application_health(container_name)

        if health["is_healthy"]:
            return {
                "success": True,
                "message": (
                    "Container recovered and application is healthy."
                ),
                "attempts": len(previous_attempts) + 1,
                "restart": restart_result,
                "health": health,
                "health_checks_enabled": True
            }

        time.sleep(2)

    # Step 10: Recovery timeout
    return {
        "success": False,
        "message": (
            "Container restarted, but application health "
            "verification timed out."
        ),
        "attempts": len(previous_attempts) + 1,
        "restart": restart_result,
        "health": check_application_health(container_name),
        "health_checks_enabled": True
    }
