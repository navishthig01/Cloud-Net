
from pathlib import Path
from typing import Iterator


# Project ke datasets folder ka path
PROJECT_ROOT = Path(__file__).resolve().parents[4]
DATASET_ROOT = PROJECT_ROOT / "datasets"


def read_log_file(
    file_path: Path,
    dataset_name: str,
    chunk_size: int = 5000
) -> Iterator[list[dict]]:
    """
    Reads a log file in small chunks instead of loading
    the entire file into memory.
    """

    if not file_path.exists():
        raise FileNotFoundError(f"Dataset file not found: {file_path}")

    chunk = []

    with file_path.open(
        "r",
        encoding="utf-8",
        errors="replace"
    ) as file:

        for line_number, line in enumerate(file, start=1):
            message = line.strip()

            if not message:
                continue

            chunk.append({
                "dataset": dataset_name,
                "source_file": file_path.name,
                "line_number": line_number,
                "raw_message": message
            })

            if len(chunk) >= chunk_size:
                yield chunk
                chunk = []

    if chunk:
        yield chunk


def load_hdfs_logs(chunk_size: int = 5000):
    """Reads the HDFS raw log file in chunks."""

    file_path = (
        DATASET_ROOT
        / "HDFS"
        / "extracted"
        / "HDFS.log"
    )

    return read_log_file(
        file_path,
        dataset_name="HDFS",
        chunk_size=chunk_size
    )


def load_openstack_logs(chunk_size: int = 5000):
    """Reads all three OpenStack log files in chunks."""

    openstack_dir = DATASET_ROOT / "OpenStack"

    filenames = [
        "openstack_abnormal.log",
        "openstack_normal1.log",
        "openstack_normal2.log"
    ]

    for filename in filenames:
        file_path = openstack_dir / filename

        yield from read_log_file(
            file_path,
            dataset_name="OpenStack",
            chunk_size=chunk_size
        )
