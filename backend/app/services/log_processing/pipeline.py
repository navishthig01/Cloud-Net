
from app.services.log_processing.ingestion import (
    load_hdfs_logs,
    load_openstack_logs
)
from app.services.log_processing.preprocessing import preprocess_record
from app.services.log_processing.drain_parser import DrainLogParser
from app.services.log_processing.feature_extraction import extract_features
from app.services.log_processing.label_mapping import (
    load_hdfs_labels,
    load_openstack_anomaly_ids,
    get_record_label
)


def process_record(
    record: dict,
    parser: DrainLogParser,
    hdfs_labels: dict,
    openstack_ids: set
) -> dict:
    """Process one log record through the complete pipeline."""

    # Step 1: Clean and extract basic log fields
    processed = preprocess_record(record)

    # Step 2: Identify the log pattern using Drain3
    drain_result = parser.parse_message(processed["message"])

    # Step 3: Extract numerical features
    features = extract_features(
        record,
        {**processed, **drain_result}
    )

    # Step 4: Match the original dataset label
    label = get_record_label(
        record,
        features["entity_id"],
        hdfs_labels,
        openstack_ids
    )

    # Step 5: Return the final processed record
    return {
        **processed,
        "event_id": drain_result["event_id"],
        "parsed_template": drain_result["template"],
        "change_type": drain_result["change_type"],
        "cluster_size": drain_result["cluster_size"],
        "features": features,
        "label": label
    }


def process_dataset(
    dataset_name: str,
    chunk_size: int = 5000
):
    """Process HDFS or OpenStack logs in memory-efficient chunks."""

    if dataset_name == "HDFS":
        log_chunks = load_hdfs_logs(chunk_size)
        hdfs_labels = load_hdfs_labels()
        openstack_ids = set()

    elif dataset_name == "OpenStack":
        log_chunks = load_openstack_logs(chunk_size)
        hdfs_labels = {}
        openstack_ids = load_openstack_anomaly_ids()

    else:
        raise ValueError("Unsupported dataset name")

    # One parser is shared across the complete dataset.
    parser = DrainLogParser()

    for chunk in log_chunks:
        for record in chunk:
            yield process_record(
                record,
                parser,
                hdfs_labels,
                openstack_ids
            )
