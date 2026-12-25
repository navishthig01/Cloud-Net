
import docker
from docker.errors import DockerException


def get_docker_client():
    """
    Connect to the local Docker Engine.
    """

    try:
        client = docker.from_env()

        # Verify Docker Engine connection
        client.ping()

        return client

    except DockerException as error:
        raise RuntimeError(
            f"Could not connect to Docker Engine: {error}"
        ) from error


def check_docker_connection():
    """
    Check whether Docker Engine is available.
    """

    try:
        client = get_docker_client()

        return {
            "connected": True,
            "message": "Docker Engine connected successfully"
        }

    except RuntimeError as error:
        return {
            "connected": False,
            "message": str(error)
        }
