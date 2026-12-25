
from datetime import datetime

from app.db.database import SessionLocal
from app.models.models import ExperimentRun


def record_experiment(
    dataset_name: str,
    model_name: str,
    metrics: dict,
    status: str,
    started_at: datetime,
):
    """
    Save a model training experiment in PostgreSQL.
    """

    db = SessionLocal()

    try:
        experiment = ExperimentRun(
            dataset_name=dataset_name,
            model_name=model_name,
            metrics=metrics,
            status=status,
            started_at=started_at,
            completed_at=datetime.now()
        )

        db.add(experiment)
        db.commit()
        db.refresh(experiment)

        return {
            "experiment_id": experiment.id,
            "dataset_name": experiment.dataset_name,
            "model_name": experiment.model_name,
            "status": experiment.status
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
