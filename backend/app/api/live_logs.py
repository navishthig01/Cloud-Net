
import asyncio
import logging
from contextlib import suppress

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.db.database import SessionLocal
from app.models.models import LogRecord
from app.services.log_processing.live_log_collector import LiveLogCollector
from app.services.log_processing.live_log_storage import (
    save_live_logs_to_database,
)
from app.services.log_processing.live_anomaly_detector import (
    save_live_anomaly,
)

router = APIRouter()
logger = logging.getLogger(__name__)


def get_next_record(stream):
    """Get next Docker record without propagating StopIteration."""

    try:
        return next(stream)
    except StopIteration:
        return None


@router.websocket("/ws/live-logs")
async def live_logs(websocket: WebSocket):
    await websocket.accept()

    collector = LiveLogCollector(container_name="cloud-net-test")
    stream = None

    try:
        await websocket.send_json({
            "type": "connection",
            "status": "connected",
            "message": "Live Docker streaming connected.",
        })

        stream = collector.stream()

        while True:
            record = await asyncio.to_thread(
                get_next_record,
                stream,
            )

            if record is None:
                break

            db = SessionLocal()

            try:
                # Step 1: Save the incoming Docker log.
                storage_result = save_live_logs_to_database(
                    db,
                    [record],
                )

                # Step 2: Find the saved database record.
                saved_records = storage_result.get(
                    "saved_records",
                    [],
                )

                log_record_id = (
                    saved_records[0].get("log_record_id")
                    if saved_records
                    else None
                )

                anomaly_result = {
                    "detected": False,
                    "saved": False,
                    "reason": "Log record ID not available.",
                }

                # Step 3: Run live rule-based anomaly detection.
                if log_record_id is not None:
                    anomaly_result = save_live_anomaly(
                        db,
                        record,
                        log_record_id,
                    )

                    db.commit()

                await websocket.send_json({
                    "type": "log",
                    "timestamp": record["timestamp"].isoformat(),
                    "source": record["source"],
                    "container_name": record["container_name"],
                    "level": record["level"],
                    "message": record["message"],
                    "parsed_template": record["parsed_template"],
                    "log_record_id": log_record_id,
                    "storage": storage_result,
                    "anomaly": anomaly_result,
                })

            except Exception:
                db.rollback()
                raise

            finally:
                db.close()

    except WebSocketDisconnect:
        logger.info("Live log client disconnected.")

    except Exception:
        logger.exception("Live Docker streaming failed.")

        with suppress(Exception):
            await websocket.close(code=1011)

    finally:
        if stream is not None:
            with suppress(Exception):
                stream.close()
