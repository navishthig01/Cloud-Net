# Cloud Net – System Architecture

## 1. Architecture Overview

Cloud Net follows a modular client-server architecture integrating a React frontend, FastAPI backend, PostgreSQL database, machine learning services, and Docker-based recovery.

## 2. High-Level Architecture

```text
                 USER
                   |
                   v
          REACT + TAILWIND
             (8 Pages)
                   |
             REST API / WS
                   |
                   v
             FASTAPI BACKEND
                   |
       +-----------+-----------+
       |           |           |
       v           v           v
  LOG PROCESSING  ML ENGINE   INCIDENT
  & PARSING       (3 Models)  MANAGEMENT
       |           |           |
       +-----------+-----------+
                   |
                   v
             RCA ENGINE
                   |
                   v
             POSTGRESQL
                   |
                   v
          DOCKER SELF-HEALING
                   |
          Health Verification
                   |
                   v
           RECOVERY HISTORY
```

## 3. Frontend Layer

Technology: React and Tailwind CSS.

The frontend provides eight pages:

1. Dashboard
2. Anomaly Monitoring
3. Log Explorer
4. Model Performance
5. Root Cause Analysis
6. Self Healing
7. Recovery History
8. Settings

The dashboard receives real-time log and anomaly updates through WebSocket.

## 4. Backend Layer

Technology: Python and FastAPI.

Backend responsibilities:

- REST API management
- Log ingestion and processing
- Anomaly detection
- Incident creation and grouping
- Root Cause Analysis
- Docker container management
- Recovery orchestration
- Health-check management
- WebSocket communication

## 5. Machine Learning Layer

Three machine learning models are implemented:

- Isolation Forest
- Random Forest
- XGBoost

HDFS v1 is used for model training and evaluation.

OpenStack logs are included in the log-processing pipeline.

## 6. Database Layer

Technology: PostgreSQL with SQLAlchemy.

The database stores:

- Log records
- Anomalies
- Incidents
- Healing actions
- Health checks
- Experiment runs
- System settings

Alembic manages database schema migrations.

## 7. Docker Self-Healing Layer

Docker integration supports controlled failure injection and recovery.

Recovery workflow:

1. Monitor container status.
2. Detect an unavailable container.
3. Check auto-healing settings.
4. Validate recovery eligibility.
5. Execute an approved restart action.
6. Verify application health.
7. Save healing and health-check history.

## 8. Real-Time Communication

WebSocket endpoint:

`/ws/live-logs`

The backend streams live Docker logs, processes log events, detects supported anomalies, saves records, and sends updates to the frontend.

## 9. Security and Reliability

- Allowlisted Docker containers
- Approved recovery actions
- Recovery attempt limits
- Cooldown configuration
- Optional health-check configuration
- Persistent recovery history

## 10. Future Scope

- Advanced log and metrics correlation
- More sophisticated RCA
- Production deployment
- Authentication and role-based access
- Expanded automated testing