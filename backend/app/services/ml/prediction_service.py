
from pathlib import Path

import joblib
import pandas as pd


# Locate the saved Random Forest model.
BACKEND_DIR = Path(__file__).resolve().parents[3]
MODEL_PATH = BACKEND_DIR / "models" / "random_forest.joblib"


# Load the model once when this module is imported.
model = joblib.load(MODEL_PATH)

# Get the exact feature order used during model training.
FEATURE_NAMES = list(model.feature_names_in_)


def predict_anomalies(feature_data):
    """
    Predict whether processed log entities are normal or anomalous.

    Input:
        feature_data: Pandas DataFrame or list of dictionaries.

    Output:
        List of prediction dictionaries.
    """

    # Convert input into a DataFrame.
    if isinstance(feature_data, pd.DataFrame):
        data = feature_data.copy()
    else:
        data = pd.DataFrame(feature_data)

    # Handle empty input.
    if data.empty:
        return []

    # Check that all required features are available.
    missing_features = [
        feature for feature in FEATURE_NAMES
        if feature not in data.columns
    ]

    if missing_features:
        raise ValueError(
            f"Missing required features: {missing_features}"
        )

    # Arrange features in the exact training order.
    data = data[FEATURE_NAMES]

    # Ensure all feature values are numeric.
    data = data.apply(pd.to_numeric, errors="raise")

    # Reject missing or infinite values.
    if data.isna().any().any():
        raise ValueError("Input contains missing feature values.")

    if not data.map(lambda value: pd.notna(value) and abs(value) != float("inf")).all().all():
        raise ValueError("Input contains infinite feature values.")

    # Predict class: 0 = Normal, 1 = Anomaly.
    predictions = model.predict(data)

    # Get the probability corresponding to the anomaly class.
    anomaly_class_index = list(model.classes_).index(1)
    probabilities = model.predict_proba(data)[:, anomaly_class_index]

    # Prepare the results.
    results = []

    for prediction, probability in zip(predictions, probabilities):
        results.append({
            "prediction": int(prediction),
            "label": "Anomaly" if prediction == 1 else "Normal",
            "anomaly_score": float(probability)
        })

    return results
