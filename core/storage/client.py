"""Object storage utilities for S3-compatible services."""
import logging
from typing import Optional
from io import BytesIO

logger = logging.getLogger(__name__)


class StorageClient:
    """
    S3-compatible object storage client.

    Handles uploading and retrieving evaluation logs and artifacts.
    """

    def __init__(
        self,
        endpoint: str,
        bucket: str,
        access_key: str,
        secret_key: str,
    ):
        """
        Initialize storage client.

        Args:
            endpoint: S3 endpoint URL
            bucket: Bucket name
            access_key: S3 access key
            secret_key: S3 secret key
        """
        self.endpoint = endpoint
        self.bucket = bucket
        self.access_key = access_key
        self.secret_key = secret_key
        self.client = None

        try:
            import boto3
            self.client = boto3.client(
                "s3",
                endpoint_url=endpoint,
                aws_access_key_id=access_key,
                aws_secret_access_key=secret_key,
            )
        except ImportError:
            logger.warning("boto3 not installed - S3 storage will not work")

    def upload_logs(
        self,
        submission_id: str,
        content: str,
        content_type: str = "text/plain",
    ) -> str | None:
        """
        Upload execution logs to object storage.

        Args:
            submission_id: Submission ID for organizing logs
            content: Log content to upload
            content_type: MIME type of content

        Returns:
            Public URL of uploaded object or None if upload failed
        """
        if not self.client:
            logger.warning("S3 client not initialized")
            return None

        try:
            key = f"submissions/{submission_id}/logs.txt"
            self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=content.encode("utf-8"),
                ContentType=content_type,
            )
            url = f"{self.endpoint}/{self.bucket}/{key}"
            logger.info(f"Uploaded logs to {url}")
            return url
        except Exception as e:
            logger.error(f"Failed to upload logs: {e}")
            return None

    def upload_results(
        self,
        submission_id: str,
        content: str,
        filename: str = "results.json",
    ) -> str | None:
        """
        Upload test results JSON to object storage.

        Args:
            submission_id: Submission ID
            content: JSON content to upload
            filename: Filename in storage

        Returns:
            Public URL or None if failed
        """
        if not self.client:
            return None

        try:
            key = f"submissions/{submission_id}/{filename}"
            self.client.put_object(
                Bucket=self.bucket,
                Key=key,
                Body=content.encode("utf-8"),
                ContentType="application/json",
            )
            return f"{self.endpoint}/{self.bucket}/{key}"
        except Exception as e:
            logger.error(f"Failed to upload results: {e}")
            return None

    def retrieve_logs(self, submission_id: str) -> str | None:
        """
        Retrieve logs from object storage.

        Args:
            submission_id: Submission ID

        Returns:
            Log content or None if not found
        """
        if not self.client:
            return None

        try:
            key = f"submissions/{submission_id}/logs.txt"
            response = self.client.get_object(Bucket=self.bucket, Key=key)
            return response["Body"].read().decode("utf-8")
        except Exception as e:
            logger.warning(f"Failed to retrieve logs: {e}")
            return None
