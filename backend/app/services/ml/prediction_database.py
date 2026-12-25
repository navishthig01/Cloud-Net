
from pathlib import Path
import json

import pandas as pd
from sqlalchemy.orm import Session

from app.models.models import LogRecord, Anomaly
from app.services.ml.prediction_service import (
    predict_anomalies,
    FEATURE_NAMES,
)


PROJECT_ROOT = Path(__file__).resolve().parents[4]

DATASET_FILE = (
    PROJECT_ROOT
    / "datasets"
    / "processed"
    / "ml"
    / "hdfs_ml_dataset.csv"
)


def save_dataframe_predictions_to_database(
    db: Session,
    dataframe: pd.DataFrame,
):
    """Predict uploaded aggregate CSV data and save anomalies."""

    if dataframe.empty:
        raise ValueError("Uploaded CSV is empty.")

    required_columns = FEATURE_NAMES + ["dataset", "entity_id"]

    missing = [
        column for column in required_columns
        if column not in dataframe.columns
    ]

    if missing:
        raise ValueError(f"Missing CSV columns: {missing}")

    if dataframe[["dataset", "entity_id"]].isna().any().any():
        raise ValueError("Dataset and entity_id cannot be empty.")

    dataframe = dataframe.copy()

    predictions = predict_anomalies(
        dataframe[FEATURE_NAMES]
    )

    total_anomalies = 0
    total_duplicates = 0

    try:
        for (_, row), prediction in zip(
            dataframe.iterrows(),
            predictions,
        ):
            if prediction["prediction"] != 1:
                continue

            dataset_name = str(row["dataset"]).strip()
            entity_id = str(row["entity_id"]).strip()

            if not dataset_name or not entity_id:
                raise ValueError(
                    "Dataset and entity_id cannot be blank."
                )

            event_id = (
                f"ml_prediction:{dataset_name}:"
                f"{entity_id}:random_forest"
            )

            existing = (
                db.query(LogRecord)
                .filter(LogRecord.event_id == event_id)
                .first()
            )

            if existing is not None:
                total_duplicates += 1
                continue

            score = float(prediction["anomaly_score"])

            if score >= 0.80:
                severity = "High"
            elif score >= 0.50:
                severity = "Medium"
            else:
                severity = "Low"

            feature_summary = json.loads(
                row[FEATURE_NAMES].to_json()
            )

            metadata = {
                "record_type": "entity_level_ml_summary",
                "dataset": dataset_name,
                "entity_id": entity_id,
                "features": feature_summary,
                "upload_type": "csv",
            }

            log_record = LogRecord(
                source=dataset_name,
                container_name=None,
                level=None,
                message=(
                    "Entity-level aggregate anomaly prediction "
                    f"for {dataset_name} entity {entity_id}. "
                    "This is an ML summary, not an original log line."
                ),
                parsed_template="entity_level_ml_prediction",
                event_id=event_id,
                raw_metadata=metadata,
            )

            db.add(log_record)
            db.flush()

            anomaly = Anomaly(
                log_record_id=log_record.id,
                anomaly_score=score,
                detection_model="Random Forest",
                severity=severity,
                description=(
                    f"ML model detected an anomaly for entity "
                    f"{entity_id} in {dataset_name}. "
                    f"Probability: {score:.4f}"
                ),
            )

            db.add(anomaly)
            total_anomalies += 1

        db.commit()

        return {
            "status": "success",
            "total_processed": len(dataframe),
            "anomalies_saved": total_anomalies,
            "duplicates_skipped": total_duplicates,
            "normal_records": len(dataframe) - sum(
                item["prediction"] == 1
                for item in predictions
            ),
        }

    except Exception:
        db.rollback()
        raise


def save_ml_predictions_to_database(
    db: Session,
    chunk_size: int = 5000,
    max_rows: int | None = None,
):
    """Import predictions from the existing HDFS ML dataset."""

    if not DATASET_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATASET_FILE}"
        )

    total_processed = 0
    total_anomalies = 0
    total_duplicates = 0

    try:
        for chunk in pd.read_csv(
            DATASET_FILE,
            chunksize=chunk_size,
        ):
            if max_rows is not None:
                remaining = max_rows - total_processed

                if remaining <= 0:
                    break

                chunk = chunk.head(remaining)

            if chunk.empty:
                break

            result = save_dataframe_predictions_to_database(
                db,
                chunk,
            )

            total_processed += result["total_processed"]
            total_anomalies += result["anomalies_saved"]
            total_duplicates += result["duplicates_skipped"]

            if max_rows is not None and total_processed >= max_rows:
                break

        return {
            "status": "success",
            "total_processed": total_processed,
            "anomalies_saved": total_anomalies,
            "duplicates_skipped": total_duplicates,
        }

    except Exception:
        db.rollback()
        raise
