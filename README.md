# Cloud Net
### AI-Powered Log Anomaly Detection, Root Cause Analysis & Automated Self-Healing

Cloud Net is an AI-powered cloud infrastructure monitoring system that detects abnormal log patterns, identifies potential root causes, monitors service health, and performs automated recovery using Docker.

The project combines machine learning, log analysis, real-time monitoring, and container-based self-healing to improve infrastructure reliability.

## Key Features

- **Log Anomaly Detection:** Detects abnormal log patterns using machine learning and rule-based detection.
- **Machine Learning Models:** Implements Isolation Forest, Random Forest, and XGBoost.
- **Root Cause Analysis:** Analyzes detected anomalies and assigns possible causes and severity.
- **Automated Self-Healing:** Supports controlled Docker container recovery.
- **Health Monitoring:** Checks container health after recovery.
- **Live Log Monitoring:** Streams logs through WebSocket connections.
- **CSV Log Upload:** Allows users to upload log datasets for analysis.
- **Incident Management:** Stores and tracks anomalies, incidents, and recovery actions.
- **Dashboard:** Displays monitoring information, anomalies, incidents, and model performance.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | React.js, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | PostgreSQL, SQLAlchemy |
| Database Migrations | Alembic |
| Machine Learning | Scikit-learn, XGBoost |
| Log Processing | Drain3 |
| Containerization | Docker |
| Real-time Communication | WebSocket |
| Data Processing | Pandas, NumPy |

## System Architecture

```text
             Log Sources
                  |
          CSV Upload / Live Logs
                  |
                  v
          FastAPI Backend
                  |
                  v
          Log Processing
             Drain3
                  |
                  v
          Feature Extraction
                  |
                  v
        Machine Learning Models
       /          |            \
 Isolation     Random        XGBoost
 Forest        Forest
       \          |            /
                  |
                  v
          Anomaly Detection
                  |
                  v
          Root Cause Analysis
                  |
                  v
          Incident Management
                  |
                  v
          Docker Self-Healing
                  |
                  v
          Health Verification
                  |
                  v
           PostgreSQL Database

        React Dashboard
        communicates with
           FastAPI Backend
```

## Machine Learning Models

Cloud Net implements three machine learning algorithms for anomaly detection.

| Model | Accuracy | Precision | Recall | F1 Score | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Isolation Forest | 69.43% | 8.74% | 100% | 16.08% | 93.12% |
| Random Forest | 99.94% | 98.10% | 99.73% | 98.91% | 99.97% |
| XGBoost | 99.92% | 97.42% | 99.82% | 98.61% | 99.998% |

*These are the recorded evaluation results for the implemented dataset and evaluation setup. Results may vary with different data and configurations.*

## Dataset

The project uses publicly available log datasets:

- **HDFS v1:** Distributed file system logs.
- **OpenStack:** Cloud infrastructure logs.

The logs are processed to extract useful features such as log counts, error counts, warning counts, message lengths, and unique event counts.

## Dashboard Modules

The React frontend includes eight modules:

1. Dashboard
2. Anomaly Monitoring
3. Log Explorer
4. Root Cause Analysis
5. Self-Healing
6. Recovery History
7. Model Performance
8. Settings
## Application Screenshots

### Dashboard
![Cloud Net Dashboard](docs/screenshots/dashboard.png)

### Anomaly Monitoring
![Anomaly Monitoring](docs/screenshots/anomaly-monitoring.png)

### Root Cause Analysis
![Root Cause Analysis](docs/screenshots/root-cause-analysis.png)

### Self-Healing
![Self-Healing](docs/screenshots/self-healing.png)

## Project Structure

```text
cloud-net/
│
├── backend/
│   ├── app/
│   ├── models/
│   ├── results/
│   ├── tests/
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── pages/
│   │   ├── components/
│   │   └── services/
│   └── package.json
│
├── datasets/
│
├── docker/
│   └── test-service/
│
├── docs/
│   ├── architecture/
│   ├── reports/
│   └── screenshots/
│
├── .gitignore
└── README.md
```

## Local Setup

### Prerequisites

