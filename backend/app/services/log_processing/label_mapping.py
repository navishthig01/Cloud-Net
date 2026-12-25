
import csv
import re
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATASET_ROOT = PROJECT_ROOT / "datasets"


def load_hdfs_labels() -> dict:
    """Load HDFS block-level labels from the original CSV."""

    label_file = (
        DATASET_ROOT
        / "HDFS"
        / "extracted"
        / "preprocessed"
        / "anomaly_label.csv"
    )

    if not label_file.exists():
        raise FileNotFoundError(label_file)

    labels = {}

    with label_file.open(
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:
            labels[row["BlockId"]] = row["Label"]

    return labels


def load_openstack_anomaly_ids() -> set:
    """Load the OpenStack VM IDs explicitly marked as anomalous."""

    label_file = DATASET_ROOT / "OpenStack" / "anomaly_labels.txt"

    if not label_file.exists():
        raise FileNotFoundError(label_file)

    content = label_file.read_text(encoding="utf-8")

    return set(
        re.findall(
            r"\b[0-9a-fA-F]{8}-"
            r"[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{4}-"
            r"[0-9a-fA-F]{12}\b",
            content
        )
    )


def get_record_label(
    record: dict,
    entity_id: str | None,
    hdfs_labels: dict,
    openstack_anomaly_ids: set
) -> str | None:
    """Find the original label associated with a log record."""

    if record["dataset"] == "HDFS":

        if not entity_id:
            return None

        return hdfs_labels.get(entity_id)

    if record["dataset"] == "OpenStack":

        if not entity_id:
            return "Unknown"

        if entity_id in openstack_anomaly_ids:
            return "Anomaly"

        if record["source_file"] in [
            "openstack_normal1.log",
            "openstack_normal2.log"
        ]:
            return "Normal"

        return "Unknown"

    return None
