
from app.services.docker_manager.docker_client import get_docker_client


# Only registered test containers are allowed.
ALLOWED_CONTAINERS = {
    "cloud-net-test": {
        "image": "cloud-net-test-service:1.0"
    }
}


def get_allowed_container(container_name: str):
    """
    Return a container only if its name and image are approved.
    """

    if container_name not in ALLOWED_CONTAINERS:
        raise PermissionError(
            f"Container '{container_name}' is not authorized."
        )

    client = get_docker_client()

    try:
        container = client.containers.get(container_name)
        container.reload()

    except Exception as error:
        raise RuntimeError(
            f"Could not find container: {container_name}"
        ) from error

    expected_image = ALLOWED_CONTAINERS[container_name]["image"]
    actual_image = container.image.tags

    if expected_image not in actual_image:
        raise PermissionError(
            f"Container '{container_name}' is using an unauthorized image."
        )

    return container


def get_container_status(container_name: str):
    """
    Get the current status of an approved container.
    """

    container = get_allowed_container(container_name)

    return {
        "container_name": container.name,
        "container_id": container.short_id,
        "status": container.status,
        "running": container.status == "running"
    }


def restart_container(container_name: str):
    """
    Restart only an authorized test container.
    """

    container = get_allowed_container(container_name)

    container.restart(timeout=10)
    container.reload()

    return {
        "container_name": container.name,
        "status": container.status,
        "restart_command_completed": container.status == "running"
    }
