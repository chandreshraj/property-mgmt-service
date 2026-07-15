from io import BytesIO
from typing import Iterable
from urllib.parse import urljoin

from minio import Minio
from minio.error import S3Error

from app.core.config import settings


class MinIOClient:
    def __init__(self) -> None:
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=False,
        )
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        if not self.client.bucket_exists(settings.minio_bucket):
            self.client.make_bucket(settings.minio_bucket)

    def upload_file(self, object_name: str, data: bytes, content_type: str) -> str:
        stream = BytesIO(data)
        self.client.put_object(
            settings.minio_bucket,
            object_name,
            data=stream,
            length=len(data),
            content_type=content_type,
        )
        return urljoin(f"http://{settings.minio_endpoint}/", f"{settings.minio_bucket}/{object_name}")

    def upload_images(self, images: Iterable[tuple[str, bytes, str]]) -> list[str]:
        urls: list[str] = []
        for object_name, data, content_type in images:
            urls.append(self.upload_file(object_name, data, content_type))
        return urls
