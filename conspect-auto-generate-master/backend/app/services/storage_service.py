"""S3 storage service using MinIO."""

import io
from typing import Optional, BinaryIO
from minio import Minio
from minio.error import S3Error

from app.config import get_settings


class S3StorageService:
    """S3-compatible storage service using MinIO."""

    def __init__(
        self,
        endpoint: str,
        access_key: str,
        secret_key: str,
        bucket_name: str = "isay-videos",
        secure: bool = False
    ):
        """
        Initialize S3 storage service.

        Args:
            endpoint: MinIO endpoint
            access_key: Access key
            secret_key: Secret key
            bucket_name: Bucket name
            secure: Use HTTPS
        """
        self._client = Minio(
            endpoint=endpoint,
            access_key=access_key,
            secret_key=secret_key,
            secure=secure
        )
        self._bucket_name = bucket_name
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        """Ensure bucket exists, create if not."""
        try:
            if not self._client.bucket_exists(self._bucket_name):
                self._client.make_bucket(self._bucket_name)
                print(f"Created bucket: {self._bucket_name}")
        except S3Error as e:
            print(f"Error ensuring bucket: {e}")
            raise

    def upload_file(
        self, 
        file_data: BinaryIO, 
        object_name: str,
        content_type: str = "application/octet-stream",
        file_size: Optional[int] = None
    ) -> str:
        """
        Upload file to S3.

        Args:
            file_data: File data (binary stream)
            object_name: Object name in S3
            content_type: Content type
            file_size: File size in bytes

        Returns:
            S3 key (object name)

        Raises:
            S3Error: If upload fails
        """
        try:
            # If file_size not provided, seek to end to get size
            if file_size is None:
                file_data.seek(0, 2)  # Seek to end
                file_size = file_data.tell()
                file_data.seek(0)  # Seek back to start

            self._client.put_object(
                bucket_name=self._bucket_name,
                object_name=object_name,
                data=file_data,
                length=file_size,
                content_type=content_type
            )
            return object_name
        except S3Error as e:
            print(f"Error uploading file: {e}")
            raise

    def download_file(self, object_name: str) -> bytes:
        """
        Download file from S3.

        Args:
            object_name: Object name in S3

        Returns:
            File data as bytes

        Raises:
            S3Error: If download fails
        """
        try:
            response = self._client.get_object(
                bucket_name=self._bucket_name,
                object_name=object_name
            )
            data = response.read()
            response.close()
            response.release_conn()
            return data
        except S3Error as e:
            print(f"Error downloading file: {e}")
            raise

    def get_file_stream(self, object_name: str) -> BinaryIO:
        """
        Get file stream from S3.

        Args:
            object_name: Object name in S3

        Returns:
            File stream

        Raises:
            S3Error: If retrieval fails
        """
        try:
            response = self._client.get_object(
                bucket_name=self._bucket_name,
                object_name=object_name
            )
            return response
        except S3Error as e:
            print(f"Error getting file stream: {e}")
            raise

    def delete_file(self, object_name: str) -> None:
        """
        Delete file from S3.

        Args:
            object_name: Object name in S3

        Raises:
            S3Error: If deletion fails
        """
        try:
            self._client.remove_object(
                bucket_name=self._bucket_name,
                object_name=object_name
            )
        except S3Error as e:
            print(f"Error deleting file: {e}")
            raise

    def file_exists(self, object_name: str) -> bool:
        """
        Check if file exists in S3.

        Args:
            object_name: Object name in S3

        Returns:
            True if file exists
        """
        try:
            self._client.stat_object(
                bucket_name=self._bucket_name,
                object_name=object_name
            )
            return True
        except S3Error:
            return False

    def get_file_url(
        self, 
        object_name: str, 
        expires_seconds: int = 3600
    ) -> str:
        """
        Get presigned URL for file.

        Args:
            object_name: Object name in S3
            expires_seconds: URL expiration time in seconds

        Returns:
            Presigned URL

        Raises:
            S3Error: If URL generation fails
        """
        try:
            from datetime import timedelta
            url = self._client.presigned_get_object(
                bucket_name=self._bucket_name,
                object_name=object_name,
                expires=timedelta(seconds=expires_seconds)
            )
            return url
        except S3Error as e:
            print(f"Error generating presigned URL: {e}")
            raise

