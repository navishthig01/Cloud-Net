
from pathlib import Path
import json

import joblib
import pandas as pd

from sklearn.ensemble import IsolationForest, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    average_precision_score,
    confusion_matrix,
    classification_report
)

from xgboost import XGBClassifier

from app.services.ml.data_preparation import prepare_train_test


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parents[4]

DATASET_FILE = (
    PROJECT_ROOT
    / "datasets"
    / "processed"
    / "ml"
    / "hdfs_ml_dataset.csv"
)

MODEL_DIR = PROJECT_ROOT / "backend" / "models"
RESULT_DIR = PROJECT_ROOT / "backend" / "results"


# Calculate evaluation metrics
def evaluate_model(model_name, y_true, y_pred, y_score=None):

    metrics = {
        "model": model_name,
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(
            y_true, y_pred, zero_division=0
        ),
        "recall": recall_score(
            y_true, y_pred, zero_division=0
        ),
        "f1_score": f1_score(
            y_true, y_pred, zero_division=0
        ),
        "confusion_matrix": confusion_matrix(
            y_true, y_pred
        ).tolist()
    }

    if y_score is not None:
        metrics["roc_auc"] = roc_auc_score(y_true, y_score)
        metrics["pr_auc"] = average_precision_score(
            y_true, y_score
        )

    print(f"\n{'=' * 50}")
    print(f"{model_name} Evaluation")
    print(f"{'=' * 50}")

    for key, value in metrics.items():
        print(f"{key}: {value}")

    print("\nClassification Report:")
    print(
        classification_report(
            y_true,
            y_pred,
            target_names=["Normal", "Anomaly"],
            zero_division=0
        )
    )

    return metrics


# Train Isolation Forest
def train_isolation_forest(X_train, y_train, X_test, y_test):

    print("\nTraining Isolation Forest...")

    # Train only on known normal training records
    normal_data = X_train[y_train == 0]

    model = IsolationForest(
        n_estimators=100,
        contamination="auto",
        random_state=42,
        n_jobs=-1
    )

    model.fit(normal_data)

    # Isolation Forest: -1 means anomaly, 1 means normal
    predictions = model.predict(X_test)

    y_pred = (predictions == -1).astype(int)

    # Lower decision function values indicate more unusual records
    anomaly_scores = -model.decision_function(X_test)

    metrics = evaluate_model(
        "Isolation Forest",
        y_test,
        y_pred,
        anomaly_scores
    )

    return model, metrics


# Train Random Forest
def train_random_forest(X_train, y_train, X_test, y_test):

    print("\nTraining Random Forest...")

    model = RandomForestClassifier(
        n_estimators=150,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_score = model.predict_proba(X_test)[:, 1]

    metrics = evaluate_model(
        "Random Forest",
        y_test,
        y_pred,
        y_score
    )

    return model, metrics


# Train XGBoost
def train_xgboost(X_train, y_train, X_test, y_test):

    print("\nTraining XGBoost...")

    negative_count = int((y_train == 0).sum())
    positive_count = int((y_train == 1).sum())

    scale_weight = negative_count / positive_count

    model = XGBClassifier(
        n_estimators=150,
        max_depth=6,
        learning_rate=0.1,
        scale_pos_weight=scale_weight,
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    y_score = model.predict_proba(X_test)[:, 1]

    metrics = evaluate_model(
        "XGBoost",
        y_test,
        y_pred,
        y_score
    )

    return model, metrics


# Save trained models and evaluation results
def save_results(models, results):

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    for model_name, model in models.items():

        model_file = MODEL_DIR / f"{model_name}.joblib"

        joblib.dump(model, model_file)

        print(f"Saved model: {model_file}")

    results_file = RESULT_DIR / "model_evaluation.json"

    with results_file.open("w", encoding="utf-8") as file:
        json.dump(results, file, indent=4)

    print(f"\nEvaluation results saved: {results_file}")


# Main training pipeline
def run_model_training():

    print("\nLoading HDFS ML dataset...")

    if not DATASET_FILE.exists():
        raise FileNotFoundError(
            f"HDFS dataset not found: {DATASET_FILE}"
        )

    dataframe = pd.read_csv(DATASET_FILE)

    print(f"Dataset shape: {dataframe.shape}")

    # Prepare labelled training and testing data
    X_train, X_test, y_train, y_test = prepare_train_test(
        dataframe,
        test_size=0.2
    )

    print("\nStarting model training...")

    models = {}
    results = {}

    # Isolation Forest
    isolation_model, isolation_metrics = train_isolation_forest(
        X_train, y_train, X_test, y_test
    )

    models["isolation_forest"] = isolation_model
    results["isolation_forest"] = isolation_metrics

    # Random Forest
    random_model, random_metrics = train_random_forest(
        X_train, y_train, X_test, y_test
    )

    models["random_forest"] = random_model
    results["random_forest"] = random_metrics

    # XGBoost
    xgb_model, xgb_metrics = train_xgboost(
        X_train, y_train, X_test, y_test
    )

    models["xgboost"] = xgb_model
    results["xgboost"] = xgb_metrics

    # Save everything
    save_results(models, results)

    print("\nAll model training completed successfully!")

    return models, results


if __name__ == "__main__":
    run_model_training()
