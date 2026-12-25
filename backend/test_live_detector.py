from app.services.log_processing.live_anomaly_detector import (
    detect_live_anomaly,
)

tests = [
    {
        "level": "ERROR",
        "message": "Database connection failed",
    },
    {
        "level": "CRITICAL",
        "message": "Critical system failure",
    },
    {
        "level": "INFO",
        "message": "GET /health 200 OK",
    },
    {
        "level": "INFO",
        "message": (
            '172.17.0.1 - "GET /api/test HTTP/1.1" '
            "500 Internal Server Error"
        ),
    },
]

for test in tests:
    print("Input:", test)
    print("Result:", detect_live_anomaly(test))
    print("-" * 50)