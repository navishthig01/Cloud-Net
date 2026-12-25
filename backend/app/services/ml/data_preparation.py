
from collections import defaultdict
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split

from app.services.log_processing.pipeline import process_dataset


PROJECT_ROOT = Path(__file__).resolve().parents[4]
OUTPUT_DIR = PROJECT_ROOT / "datasets" / "processed" / "ml"


def create_entity_stats():
    return {
        "log_count": 0,
        "error_count": 0,
        "error_keyword_count": 0,
        "warning_count": 0,
        "critical_count": 0,
        "info_count": 0,
        "debug_count": 0,
        "total_message_length": 0,
        "max_message_length": 0,
        "event_ids": set(),
        "labels": set()
    }


def build_entity_dataset(dataset_name: str, chunk_size: int = 5000):

    entities = defaultdict(create_entity_stats)

    print(f"\nProcessing {dataset_name} dataset...")

    processed_count = 0

    for record in process_dataset(dataset_name, chunk_size):

        entity_id = record.get("features", {}).get("entity_id")

        if not entity_id:
            continue

        stats = entities[entity_id]

        features = record["features"]
        level = features.get("log_level", 0)
        message = record.get("message", "")

        stats["log_count"] += 1

        # Count log levels separately
        if level == 1:
            stats["debug_count"] += 1
        elif level == 2:
            stats["info_count"] += 1
        elif level == 3:
            stats["warning_count"] += 1
        elif level == 4:
            stats["error_count"] += 1
        elif level == 5:
            stats["critical_count"] += 1

        # Count error-related keywords separately
        if features.get("has_error_keyword", 0):
            stats["error_keyword_count"] += 1

        # Message length statistics
        message_length = features.get(
            "message_length", len(message)
        )

        stats["total_message_length"] += message_length

        stats["max_message_length"] = max(
            stats["max_message_length"],
            message_length
        )

        # Collect event patterns
        event_id = features.get("event_id")

        if event_id is not None:
            stats["event_ids"].add(event_id)

        # Collect only known labels
        label = record.get("label")

        if label in ("Normal", "Anomaly"):
            stats["labels"].add(label)

        processed_count += 1

        if processed_count % 100000 == 0:
            print(f"Processed {processed_count:,} log records...")

    rows = []

    for entity_id, stats in entities.items():

        log_count = stats["log_count"]

        if log_count == 0:
            continue

        if len(stats["labels"]) == 1:
            label = next(iter(stats["labels"]))
        else:
            label = "Unknown"

        rows.append({
            "dataset": dataset_name,
            "entity_id": entity_id,
            "log_count": log_count,
            "error_count": stats["error_count"],
            "error_keyword_count": stats["error_keyword_count"],
            "warning_count": stats["warning_count"],
            "critical_count": stats["critical_count"],
            "info_count": stats["info_count"],
            "debug_count": stats["debug_count"],
            "average_message_length": (
                stats["total_message_length"] / log_count
            ),
            "max_message_length": stats["max_message_length"],
            "unique_event_count": len(stats["event_ids"]),
            "label": label
        })

    dataframe = pd.DataFrame(rows)

    print(f"\n{dataset_name} processing completed.")
    print(f"Total entities: {len(dataframe):,}")

    if not dataframe.empty:
        print("\nLabel distribution:")
        print(dataframe["label"].value_counts())

    return dataframe


def save_entity_dataset(dataframe: pd.DataFrame, dataset_name: str):

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_file = OUTPUT_DIR / f"{dataset_name.lower()}_ml_dataset.csv"

    dataframe.to_csv(output_file, index=False)

    print(f"\nDataset saved successfully: {output_file}")

    return output_file


def prepare_train_test(dataframe: pd.DataFrame, test_size: float = 0.2):

    labelled_data = dataframe[
        dataframe["label"].isin(["Normal", "Anomaly"])
    ].copy()

    if labelled_data.empty:
        raise ValueError("No labelled records available for training.")

    labelled_data["label"] = labelled_data["label"].map({
        "Normal": 0,
        "Anomaly": 1
    })

    X = labelled_data.drop(
        columns=["dataset", "entity_id", "label"]
    )

    y = labelled_data["label"]

    class_counts = y.value_counts()

    if len(class_counts) < 2 or class_counts.min() < 2:
        raise ValueError(
            "At least two samples from each class are required "
            "for a stratified train-test split."
        )

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=42,
        stratify=y
    )

    print("\nTraining and testing data prepared.")
    print(f"Training samples: {len(X_train):,}")
    print(f"Testing samples: {len(X_test):,}")

    return X_train, X_test, y_train, y_test


def run_data_preparation(dataset_name: str):

    dataframe = build_entity_dataset(dataset_name)

    if dataframe.empty:
        raise ValueError(
            f"No valid entity records found in {dataset_name}."
        )

    save_entity_dataset(dataframe, dataset_name)

    return dataframe
