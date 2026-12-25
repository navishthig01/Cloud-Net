
import requests


HEALTH_ENDPOINTS = {
    "cloud-net-test": {
        "url": "http://localhost:8000/health",
        "expected_service": "cloud-net-test-service"
    }
}


def check_application_health(container_name: str):
    """
    Verify application health through its registered HTTP endpoint.
    """

    if container_name not in HEALTH_ENDPOINTS:
        raise PermissionError(
            f"No health endpoint registered for: {container_name}"
        )

    endpoint_config = HEALTH_ENDPOINTS[container_name]

    health_url = endpoint_config["url"]
    expected_service = endpoint_config["expected_service"]

    try:
        response = requests.get(
            health_url,
            timeout=5
        )

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Health endpoint returned an invalid JSON structure.")

        is_healthy = (
            data.get("status") == "healthy"
            and data.get("service") == expected_service
        )

        return {
            "container_name": container_name,
            "is_healthy": is_healthy,
            "http_status": response.status_code,
            "details": data
        }

    except (requests.RequestException, ValueError) as error:
        return {
            "container_name": container_name,
            "is_healthy": False,
            "http_status": (
                response.status_code
                if "response" in locals()
                else None
            ),
            "details": {
                "error": str(error)
            }
        }
