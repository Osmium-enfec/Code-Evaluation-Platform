"""Submission processing task implementation."""
import logging
import tempfile
import shutil
from datetime import datetime
from pathlib import Path

from sqlalchemy.orm import Session
from core.db import SessionLocal
from core.models import Submission, SubmissionStatus, Result
from worker.sandbox.runner import SandboxRunner
from core.scoring import ScoringEngine
from core.storage import StorageClient
from api.config import get_settings

logger = logging.getLogger(__name__)


def process_submission(submission_id: str) -> dict:
    """
    Process a submission end-to-end.

    Orchestrates:
    1. Repository cloning
    2. Sandbox execution
    3. Result parsing
    4. Score calculation
    5. Feedback generation
    6. Result storage

    Args:
        submission_id: Submission ID to process

    Returns:
        Result dictionary with status and score
    """
    db = SessionLocal()
    settings = get_settings()

    try:
        # Fetch submission
        submission = db.query(Submission).filter(
            Submission.id == submission_id
        ).first()

        if not submission:
            logger.error(f"Submission {submission_id} not found")
            return {"status": "error", "message": "Submission not found"}

        # Update status to running
        submission.status = SubmissionStatus.RUNNING
        submission.started_at = datetime.utcnow()
        db.commit()

        logger.info(f"Processing submission {submission_id}")

        # Create temporary directory for repository
        temp_dir = tempfile.mkdtemp(prefix="submission_")

        try:
            # Clone repository
            from worker.sandbox.git_handler import clone_repository
            repo_path = clone_repository(
                submission.submission_url,
                temp_dir,
                submission.branch,
            )

            # Run tests in sandbox
            sandbox = SandboxRunner(
                image=settings.sandbox_image,
                timeout=submission.repository.timeout_seconds,
                memory_limit_mb=submission.repository.max_memory_mb,
            )

            # If specific test files are requested, run each individually to avoid module conflicts
            if submission.test_files:
                all_results = []
                combined_stdout = ""
                combined_stderr = ""
                total_passed = 0
                total_tests = 0
                all_test_results = []

                for test_file in submission.test_files:
                    # Run each test file individually to avoid pytest module conflicts
                    # Use -s to capture print output from tests (for reports)
                    test_command = f"pytest {test_file} -v -s"
                    result = sandbox.run(repo_path, test_command)

                    # Parse test results from pytest output
                    test_results, passed, total = ScoringEngine.parse_pytest_output(
                        result.get("test_output", ""),
                    )

                    combined_stdout += f"\n{'='*60}\nTest File: {test_file}\n{'='*60}\n{result.get('stdout', '')}"
                    if result.get('stderr'):
                        combined_stderr += f"\nTest File: {test_file}\n{result.get('stderr', '')}"

                    total_passed += passed
                    total_tests += total
                    all_test_results.extend(test_results)

                passed = total_passed
                total = total_tests
                result = {
                    "stdout": combined_stdout,
                    "stderr": combined_stderr,
                    "test_output": combined_stdout,
                    "exit_code": 0 if passed == total else 1,
                    "duration": 0,
                }
                test_results = all_test_results
            else:
                # Run all tests with the repository's test command
                result = sandbox.run(
                    repo_path,
                    submission.repository.test_command,
                )

                # Parse test results from pytest output
                test_results, passed, total = ScoringEngine.parse_pytest_output(
                    result.get("test_output", ""),
                )

            # Calculate score
            score = ScoringEngine.calculate_score(passed, total)

            # Generate feedback
            feedback = ScoringEngine.generate_feedback(
                test_results,
                passed,
                total,
                result.get("stderr"),
            )

            # Create result record
            result_record = Result(
                submission_id=submission_id,
                stdout=result.get("stdout"),
                stderr=result.get("stderr"),
                exit_code=result.get("exit_code"),
                test_results={"tests": [t.__dict__ for t in test_results]},
                feedback=feedback,
                execution_time_seconds=str(result.get("duration", 0)),
            )

            # Upload logs to storage
            storage = StorageClient(
                endpoint=settings.s3_endpoint,
                bucket=settings.s3_bucket,
                access_key=settings.s3_access_key,
                secret_key=settings.s3_secret_key,
            )

            logs_content = f"STDOUT:\n{result.get('stdout', '')}\n\nSTDERR:\n{result.get('stderr', '')}"
            logs_url = storage.upload_logs(submission_id, logs_content)
            result_record.logs_url = logs_url

            # Update submission with results
            submission.status = SubmissionStatus.COMPLETED
            submission.completed_at = datetime.utcnow()
            submission.score = score
            submission.passed_tests = passed
            submission.total_tests = total
            submission.result = result_record

            db.add(result_record)
            db.commit()

            logger.info(
                f"Submission {submission_id} completed: {passed}/{total} tests passed, score={score}"
            )

            return {
                "status": "completed",
                "submission_id": submission_id,
                "score": score,
                "passed": passed,
                "total": total,
            }

        except Exception as e:
            logger.error(f"Error processing submission {submission_id}: {e}")

            submission.status = SubmissionStatus.FAILED
            submission.completed_at = datetime.utcnow()
            submission.error_message = str(e)
            db.commit()

            return {
                "status": "failed",
                "submission_id": submission_id,
                "error": str(e),
            }

        finally:
            # Cleanup temporary directory
            if Path(temp_dir).exists():
                shutil.rmtree(temp_dir)

    except Exception as e:
        logger.exception(
            f"Unexpected error processing submission {submission_id}: {e}")
        return {"status": "error", "message": str(e)}

    finally:
        db.close()
