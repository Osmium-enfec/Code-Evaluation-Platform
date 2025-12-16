"""Celery worker configuration and task definitions."""
from celery import Celery
import os
import logging

logger = logging.getLogger(__name__)

# Create Celery app
celery_app = Celery(
    "code_eval_worker",
    broker=os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"),
    backend=os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0"),
)

# Configuration
celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minute hard limit
    task_soft_time_limit=25 * 60,  # 25 minute soft limit
)


@celery_app.task(bind=True, max_retries=3)
def evaluate_submission(self, submission_id: str) -> dict:
    """
    Main task for evaluating a submission.

    This task:
    1. Clones the GitHub repository
    2. Runs tests in a Docker container
    3. Parses results
    4. Updates the submission record

    Args:
        submission_id: ID of submission to evaluate

    Returns:
        Result dictionary with status and score
    """
    try:
        from worker.tasks.submission_processor import process_submission
        return process_submission(submission_id)
    except Exception as exc:
        # Retry with exponential backoff
        logger.error(f"Error evaluating submission {submission_id}: {exc}")
        raise self.retry(exc=exc, countdown=60)


if __name__ == "__main__":
    celery_app.start()
