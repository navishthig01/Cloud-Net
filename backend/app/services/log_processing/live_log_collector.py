
import hashlib
import re
import time

from collections import OrderedDict
from datetime import datetime, timezone
from typing import Generator

from app.services.docker_manager.container_manager import get_allowed_container
from app.services.log_processing.drain_parser import DrainLogParser


class LiveLogCollector:
    """Collect and parse new logs from an allowlisted Docker container."""

    def __init__(self, container_name: str = "cloud-net-test"):
        self.container_name = container_name
        self.parser = DrainLogParser()

        # Bounded cache prevents repeated delivery during polling.
        self._seen_events = OrderedDict()
        self._max_seen_events = 10000

    @staticmethod
    def _decode_log(raw_line: bytes) -> str:
        return raw_line.decode("utf-8", errors="replace").strip()

    @staticmethod
    def _extract_timestamp(message: str):
        """Extract Docker's original RFC3339 timestamp if available."""

        match = re.match(
            r"^(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}"
            r"(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))\s+(.*)$",
            message,
        )

        if not match:
            return datetime.now(timezone.utc), message

        timestamp_text = match.group(1)
        clean_message = match.group(2)

        try:
            timestamp = datetime.fromisoformat(
                timestamp_text.replace("Z", "+00:00")
            )
        except ValueError:
            timestamp = datetime.now(timezone.utc)

        return timestamp, clean_message

    @staticmethod
    def _extract_level(message: str) -> str:
        match = re.search(
            r"\b(DEBUG|INFO|WARNING|WARN|ERROR|CRITICAL|FATAL)\b",
            message,
            re.IGNORECASE,
        )

        if match:
            level = match.group(1).upper()

            if level == "WARN":
                return "WARNING"

            if level == "FATAL":
                return "CRITICAL"

            return level

        return "INFO"

    def _make_event_id(self, raw_line: bytes) -> str:
        """Generate a stable ID for the same Docker log entry."""

        digest = hashlib.sha256(raw_line).hexdigest()

        return (
            f"docker_live:{self.container_name}:{digest}"
        )

    def _parse_line(self, raw_line: bytes) -> dict | None:
        message = self._decode_log(raw_line)

        if not message:
            return None

        timestamp, message = self._extract_timestamp(message)

        if not message:
            return None

        event_id = self._make_event_id(raw_line)

        parsed = self.parser.parse_message(message)

        return {
            "timestamp": timestamp,
            "source": "docker_live",
            "container_name": self.container_name,
            "level": self._extract_level(message),
            "message": message,
            "parsed_template": parsed["template"],
            "event_id": event_id,
            "raw_metadata": {
                "dataset": "DockerLive",
                "cluster_id": parsed["event_id"],
                "change_type": parsed["change_type"],
                "cluster_size": parsed["cluster_size"],
            },
        }

    def _is_new_event(self, event_id: str) -> bool:
        if event_id in self._seen_events:
            return False

        self._seen_events[event_id] = True

        if len(self._seen_events) > self._max_seen_events:
            self._seen_events.popitem(last=False)

        return True

    def collect_recent(self, tail: int = 50) -> list[dict]:
        """Collect only events not previously delivered by this instance."""

        if not 1 <= tail <= 500:
            raise ValueError("tail must be between 1 and 500")

        container = get_allowed_container(self.container_name)

        raw_logs = container.logs(
            tail=tail,
            timestamps=True,
        )

        records = []

        for raw_line in raw_logs.splitlines():
            record = self._parse_line(raw_line)

            if record is None:
                continue

            if self._is_new_event(record["event_id"]):
                records.append(record)

        return records

    def stream(self, stop_event=None) -> Generator[dict, None, None]:
        """Stream only new Docker events."""

        container = get_allowed_container(self.container_name)

        for raw_line in container.logs(
            stream=True,
            follow=True,
            since=int(time.time()),
            timestamps=True,
        ):
            if stop_event is not None and stop_event.is_set():
                break

            record = self._parse_line(raw_line)

            if record is None:
                continue

            if self._is_new_event(record["event_id"]):
                yield record
