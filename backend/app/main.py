import os

from io import BytesIO
from pathlib import Path
import json

import pandas as pd

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    Query,
    UploadFile,
    File,
)
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from sqlalchemy.orm import Session
from sqlalchemy import text, func

from app.db.database import engine, get_db

from app.models.models import (
    Incident,
    Anomaly,
    LogRecord,
    HealingAction,
    HealthCheck,
    SystemSetting,
)

from app.api.live_logs import router as live_logs_router
from app.api.external_log_ingestion import router as external_log_ingestion_router

from app.services.incident_management.incident_manager import (
    process_incidents,
)

from app.services.docker_manager.docker_client import (
    check_docker_connection,
)

from app.services.docker_manager.container_manager import (
    get_container_status,
)

from app.services.docker_manager.fault_injector import (
    stop_test_container,
)

from app.services.docker_manager.healing_service import (
    execute_and_record_recovery,
)

from app.services.ml.prediction_database import (
    save_dataframe_predictions_to_database,
)


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

MODEL_RESULTS_FILE = (
    Path(__file__).resolve().parents[1]
    / "results"
    / "model_evaluation.json"
)


# --------------------------------------------------
# SETTINGS REQUEST SCHEMA
# --------------------------------------------------

class SettingsUpdate(BaseModel):
    notifications_enabled: bool
    auto_healing_enabled: bool
    health_checks_enabled: bool
    max_recovery_attempts: int = Field(ge=1, le=2)
    cooldown_seconds: int = Field(ge=60)


# --------------------------------------------------
# SETTINGS HELPER
# --------------------------------------------------

def get_or_create_settings(db: Session):
    settings = (
        db.query(SystemSetting)
        .filter(SystemSetting.id == 1)
        .first()
    )

    if settings is None:
        settings = SystemSetting(
            id=1,
            notifications_enabled=True,
            auto_healing_enabled=True,
            health_checks_enabled=True,
            max_recovery_attempts=2,
            cooldown_seconds=60,
        )

        db.add(settings)
        db.commit()
        db.refresh(settings)

    return settings


def serialize_settings(settings):
    return {
        "id": settings.id,
        "notifications_enabled": settings.notifications_enabled,
        "auto_healing_enabled": settings.auto_healing_enabled,
        "health_checks_enabled": settings.health_checks_enabled,
        "max_recovery_attempts": settings.max_recovery_attempts,
        "cooldown_seconds": settings.cooldown_seconds,
        "updated_at": settings.updated_at,
    }


# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Cloud Net API",
    description="AI-Powered Log Anomaly Detection and Automated Self-Healing",
    version="1.0.0",
)

# Register live log WebSocket router
app.include_router(live_logs_router)
app.include_router(external_log_ingestion_router)


# --------------------------------------------------
# CORS CONFIGURATION
# --------------------------------------------------

frontend_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

configured_origins = os.getenv("FRONTEND_URL", "")
frontend_origins.extend(
    origin.strip().rstrip("/")
    for origin in configured_origins.split(",")
    if origin.strip()
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(set(frontend_origins)),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# BASIC HEALTH ROUTES
# --------------------------------------------------

@app.get("/")
def root():
    return {
        "message": "Welcome to Cloud Net API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/health/db")
def database_health():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "healthy",
            "database": "connected",
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# ML MODEL PERFORMANCE
# --------------------------------------------------

@app.get("/api/ml/model-performance")
def get_model_performance():
    """
    Return saved evaluation metrics for trained ML models.
    Reads existing JSON results without retraining models.
    """

    if not MODEL_RESULTS_FILE.exists():
        raise HTTPException(
            status_code=404,
            detail="Model evaluation results file not found.",
        )

    try:
        with MODEL_RESULTS_FILE.open(
            "r",
            encoding="utf-8",
        ) as file:
            results = json.load(file)

        if not isinstance(results, dict) or not results:
            raise HTTPException(
                status_code=500,
                detail="Model evaluation results are empty or invalid.",
            )

        required_models = [
            "isolation_forest",
            "random_forest",
            "xgboost",
        ]

        for model_name in required_models:
            if model_name not in results:
                raise HTTPException(
                    status_code=500,
                    detail=f"Evaluation results missing for {model_name}.",
                )

        return {
            "dataset": "HDFS v1",
            "training_split": 80,
            "testing_split": 20,
            "feature_count": 10,
            "models": results,
        }

    except HTTPException:
        raise

    except json.JSONDecodeError:
        raise HTTPException(
            status_code=500,
            detail="Model evaluation JSON file contains invalid JSON.",
        )

    except OSError as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to read model evaluation results: {str(error)}",
        )


# --------------------------------------------------
# SYSTEM SETTINGS - GET
# --------------------------------------------------

@app.get("/api/settings")
def get_settings(db: Session = Depends(get_db)):
    try:
        settings = get_or_create_settings(db)
        return serialize_settings(settings)

    except Exception as error:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# SYSTEM SETTINGS - UPDATE
# --------------------------------------------------

@app.put("/api/settings")
def update_settings(
    payload: SettingsUpdate,
    db: Session = Depends(get_db),
):
    try:
        settings = get_or_create_settings(db)

        settings.notifications_enabled = payload.notifications_enabled
        settings.auto_healing_enabled = payload.auto_healing_enabled
        settings.health_checks_enabled = payload.health_checks_enabled
        settings.max_recovery_attempts = payload.max_recovery_attempts
        settings.cooldown_seconds = payload.cooldown_seconds

        db.commit()
        db.refresh(settings)

        return {
            "message": "Settings saved successfully.",
            "settings": serialize_settings(settings),
        }

    except Exception as error:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# CSV UPLOAD AND ML PREDICTION
# --------------------------------------------------

@app.post("/api/upload/csv")
async def upload_csv(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    if not file.filename or not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Please upload a valid CSV file.",
        )

    try:
        contents = await file.read()

        if not contents:
            raise HTTPException(
                status_code=400,
                detail="Uploaded CSV file is empty.",
            )

        if len(contents) > 20 * 1024 * 1024:
            raise HTTPException(
                status_code=413,
                detail="CSV file size cannot exceed 20 MB.",
            )

        dataframe = pd.read_csv(BytesIO(contents))

        if dataframe.empty:
            raise HTTPException(
                status_code=400,
                detail="CSV contains no data rows.",
            )

        result = save_dataframe_predictions_to_database(
            db=db,
            dataframe=dataframe,
        )

        return {
            "message": "CSV processed successfully.",
            "filename": file.filename,
            "predictions": result,
        }

    except HTTPException:
        raise

    except (ValueError, UnicodeDecodeError, pd.errors.ParserError) as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error),
        )

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail=f"CSV processing failed: {str(error)}",
        )

    finally:
        await file.close()


# --------------------------------------------------
# INCIDENT PROCESSING
# --------------------------------------------------

@app.post("/api/incidents/process")
def process_incident_records(
    window_minutes: int = Query(default=5, ge=1),
    anomaly_ids: list[int] | None = Query(default=None),
    db: Session = Depends(get_db),
):
    try:
        return process_incidents(
            db,
            window_minutes=window_minutes,
            anomaly_ids=anomaly_ids,
        )

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# GET ALL INCIDENTS
# --------------------------------------------------

@app.get("/api/incidents")
def get_incidents(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    incidents = (
        db.query(Incident)
        .order_by(Incident.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "root_cause": item.root_cause,
            "severity": item.severity,
            "status": item.status,
            "created_at": item.created_at,
        }
        for item in incidents
    ]


# --------------------------------------------------
# INCIDENT METRICS - DASHBOARD
# --------------------------------------------------

@app.get("/api/incidents/metrics")
def incident_metrics(db: Session = Depends(get_db)):
    total_incidents = db.query(Incident).count()
    total_anomalies = db.query(Anomaly).count()

    linked_anomalies = (
        db.query(Anomaly)
        .filter(Anomaly.incident_id.isnot(None))
        .count()
    )

    severity_rows = (
        db.query(Incident.severity, func.count(Incident.id))
        .group_by(Incident.severity)
        .all()
    )

    status_rows = (
        db.query(Incident.status, func.count(Incident.id))
        .group_by(Incident.status)
        .all()
    )

    return {
        "total_incidents": total_incidents,
        "total_anomalies": total_anomalies,
        "linked_anomalies": linked_anomalies,
        "severity_distribution": {
            str(key): value for key, value in severity_rows
        },
        "status_distribution": {
            str(key): value for key, value in status_rows
        },
    }


# --------------------------------------------------
# GET SINGLE INCIDENT
# --------------------------------------------------

@app.get("/api/incidents/{incident_id}")
def get_incident(
    incident_id: int,
    db: Session = Depends(get_db),
):
    incident = (
        db.query(Incident)
        .filter(Incident.id == incident_id)
        .first()
    )

    if incident is None:
        raise HTTPException(status_code=404, detail="Incident not found")

    return {
        "id": incident.id,
        "title": incident.title,
        "description": incident.description,
        "root_cause": incident.root_cause,
        "severity": incident.severity,
        "status": incident.status,
        "created_at": incident.created_at,
    }


# --------------------------------------------------
# LOG EXPLORER
# --------------------------------------------------

@app.get("/api/logs")
def get_logs(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    logs = (
        db.query(LogRecord)
        .order_by(LogRecord.timestamp.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": item.id,
            "timestamp": item.timestamp,
            "source": item.source,
            "container_name": item.container_name,
            "level": item.level,
            "message": item.message,
            "parsed_template": item.parsed_template,
            "event_id": item.event_id,
        }
        for item in logs
    ]


# --------------------------------------------------
# ANOMALY MONITORING
# --------------------------------------------------

@app.get("/api/anomalies")
def get_anomalies(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    anomalies = (
        db.query(Anomaly)
        .order_by(Anomaly.detected_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": item.id,
            "log_record_id": item.log_record_id,
            "anomaly_score": item.anomaly_score,
            "detection_model": item.detection_model,
            "severity": item.severity,
            "description": item.description,
            "detected_at": item.detected_at,
            "incident_id": item.incident_id,
        }
        for item in anomalies
    ]


# --------------------------------------------------
# DOCKER STATUS
# --------------------------------------------------

@app.get("/api/docker/status")
def docker_status():
    try:
        connection = check_docker_connection()
        container = get_container_status("cloud-net-test")

        return {
            "docker": connection,
            "container": container,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# DOCKER FAULT INJECTION
# --------------------------------------------------

@app.post("/api/docker/fault-injection")
def inject_docker_fault():
    try:
        result = stop_test_container("cloud-net-test")

        return {
            "status": "success",
            "result": result,
        }

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# DOCKER RECOVERY
# --------------------------------------------------

@app.post("/api/docker/recover")
def recover_docker_container(incident_id: int | None = None):
    try:
        return execute_and_record_recovery(
            container_name="cloud-net-test",
            incident_id=incident_id,
        )

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))


# --------------------------------------------------
# RECOVERY HISTORY
# --------------------------------------------------

@app.get("/api/docker/recovery-history")
def docker_recovery_history(
    limit: int = Query(default=100, ge=1, le=500),
    db: Session = Depends(get_db),
):
    actions = (
        db.query(HealingAction)
        .order_by(HealingAction.started_at.desc())
        .limit(limit)
        .all()
    )

    history = []

    for action in actions:
        health_check = (
            db.query(HealthCheck)
            .filter(HealthCheck.healing_action_id == action.id)
            .order_by(HealthCheck.checked_at.desc())
            .first()
        )

        history.append({
            "id": action.id,
            "incident_id": action.incident_id,
            "container_name": action.container_name,
            "action_type": action.action_type,
            "status": action.status,
            "details": action.details,
            "started_at": action.started_at,
            "finished_at": action.finished_at,
            "health_check": (
                {
                    "is_healthy": health_check.is_healthy,
                    "status": health_check.status,
                    "details": health_check.details,
                    "checked_at": health_check.checked_at,
                }
                if health_check
                else None
            ),
        })

    return history


