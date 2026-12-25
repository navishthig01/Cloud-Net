# Cloud Net – Testing and Validation Report

## 1. Overview

This document records the testing and validation performed for the Cloud Net project.

## 2. Frontend Validation

| Test | Result |
|---|---|
| React application startup | Passed |
| Eight-page navigation | Passed |
| Dashboard live updates | Passed |
| Anomaly Monitoring | Passed |
| Root Cause Analysis page | Passed |
| Model Performance page | Passed |
| Self-Healing page | Verified |
| Recovery History page | Verified |
| Settings integration | Passed |
| Production build (`npm run build`) | Passed |

## 3. Backend Validation

| Test | Result |
|---|---|
| FastAPI application startup | Passed |
| Database connectivity | Passed |
| Health API | Passed |
| Settings API | Passed |
| Log retrieval API | Passed |
| Model performance API | Passed |
| CSV upload | Previously verified |
| WebSocket automated test | Passed (1 test) |

## 4. Machine Learning Evaluation

Three models were evaluated using the HDFS v1 dataset.

| Metric | Isolation Forest | Random Forest | XGBoost |
|---|---:|---:|---:|
| Accuracy | 69.43% | 99.94% | 99.92% |
| Precision | 8.74% | 98.10% | 97.42% |
| Recall | 100% | 99.73% | 99.82% |
| F1-score | 16.08% | 98.91% | 98.61% |
| ROC-AUC | 93.12% | 99.97% | 99.998% |

Values are based on the saved model evaluation results.

## 5. Incident Management and RCA

- Incident grouping was implemented.
- Anomalies can be linked to incidents.
- Rule-based RCA identifies supported root-cause categories.
- Incident severity and confidence are recorded.
- Incident metrics are available through the API.

## 6. Docker Self-Healing Validation

The following workflow was successfully verified:

1. Docker test container was running.
2. Controlled fault injection stopped the container.
3. Recovery API was invoked.
4. Container restarted successfully.
5. Application health returned HTTP 200.
6. Healing action and health-check records were saved.
7. Recovery history displayed the successful action.

## 7. Real-Time Monitoring

- WebSocket connection established successfully.
- Live Docker log events were received.
- Log records were saved to PostgreSQL.
- Supported anomalies were detected and stored.
- Live events appeared on the dashboard.

## 8. Automated Test Results

| Test | Result |
|---|---|
| WebSocket pytest | 1 passed |
| Incident management | Not included in final automated test count |
| Live anomaly database | Not included in final automated test count |
| Live anomaly detector | Not included in final automated test count |
| RCA | Not included in final automated test count |

## 9. Known Limitations

- Live anomaly detection currently includes rule-based checks.
- RCA initially uses rule-based evidence.
- Persistent recovery attempt tracking has limitations around concurrent requests and process crashes before history persistence.
- Production self-healing requires controlled Docker Engine access.
- Additional automated integration testing remains desirable.

## 10. Conclusion

Core Cloud Net functionality has been implemented and key workflows have been manually and selectively automatically verified.

The frontend production build, WebSocket test, live monitoring,incident workflow, machine learning integration, and Docker self-healing workflow have been verified.

Further automated testing and production deployment hardening are recommended.