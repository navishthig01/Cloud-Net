
from app.services.docker_manager.container_manager import (
    get_allowed_container
)


def stop_test_container(container_name: str):
    """
    Stop only an authorized test container
    to simulate a service failure.
    """

    container = get_allowed_container(container_name)

    container.reload()

    if container.status != "running":
        return {
            "success": False,
            "message": "Container is not running. Fault injection skipped.",
            "container_name": container_name
        }

    container.stop(timeout=5)

    container.reload()

    return {
        "success": container.status == "exited",
        "container_name": container_name,
        "status": container.status,
        "fault": "container_stopped"
    }
