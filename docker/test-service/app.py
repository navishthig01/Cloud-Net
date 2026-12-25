
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from datetime import datetime, timezone

app = FastAPI(title="Cloud Net Test Service")


@app.get("/")
def home():
    return {
        "service": "Cloud Net Test Service",
        "message": "Service is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "cloud-net-test-service",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }


@app.get("/test-error")
def test_error():
    return JSONResponse(
        status_code=500,
        content={
            "status": "error",
            "message": "Controlled test error for Cloud Net anomaly detection",
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    )
