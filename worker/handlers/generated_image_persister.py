import base64
import mimetypes
import time
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlparse

import requests

from config import settings


class GeneratedImagePersistError(RuntimeError):
    pass


@dataclass(slots=True)
class PersistedImage:
    url: str
    source_url: str
    path: Path

    def to_result_item(self) -> dict[str, str]:
        return {
            "url": self.url,
            "sourceUrl": _safe_source_url_for_result(self.source_url),
        }


class GeneratedImagePersister:
    _CONTENT_TYPE_EXTENSIONS = {
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/webp": ".webp",
        "image/gif": ".gif",
    }
    _GENERIC_CONTENT_TYPES = {
        "application/octet-stream",
        "binary/octet-stream",
        "application/binary",
    }

    def __init__(self) -> None:
        self.output_dir = Path(settings.generated_media_dir)
        self.public_base_url = settings.generated_media_public_base_url.rstrip("/")
        self.timeout = (10, 120)

    def persist_images(self, *, task_id: int, urls: list[str]) -> list[dict[str, str]]:
        persisted: list[PersistedImage] = []
        task_dir = self.output_dir / "images" / str(task_id)
        task_dir.mkdir(parents=True, exist_ok=True)

        for index, source_url in enumerate(urls, start=1):
            image_bytes, content_type = self._read_image(source_url)
            extension = self._resolve_extension(source_url, content_type, image_bytes)
            path = task_dir / f"image-{index}{extension}"
            try:
                path.write_bytes(image_bytes)
            except OSError as exc:
                raise GeneratedImagePersistError(f"write generated image failed: {exc}") from exc
            persisted.append(PersistedImage(url=self._public_url(path), source_url=source_url, path=path))

        return [item.to_result_item() for item in persisted]

    def _read_image(self, source_url: str) -> tuple[bytes, str | None]:
        if source_url.startswith("data:"):
            return self._read_data_url(source_url)
        return self._download(source_url)

    def _download(self, source_url: str) -> tuple[bytes, str | None]:
        last_error: requests.RequestException | None = None
        for attempt in range(1, 4):
            try:
                with requests.get(
                    source_url,
                    stream=True,
                    timeout=self.timeout,
                    headers={"Accept": "image/*,*/*;q=0.8", "Connection": "close"},
                ) as response:
                    response.raise_for_status()
                    content_type = response.headers.get("Content-Type", "").split(";", 1)[0].strip().lower()
                    chunks: list[bytes] = []
                    for chunk in response.iter_content(chunk_size=1024 * 512):
                        if chunk:
                            chunks.append(chunk)
                    return b"".join(chunks), content_type or None
            except requests.RequestException as exc:
                last_error = exc
                if attempt < 3:
                    time.sleep(0.5 * attempt)
                    continue
        raise GeneratedImagePersistError(f"download generated image failed: {last_error}") from last_error

    def _read_data_url(self, data_url: str) -> tuple[bytes, str | None]:
        header, separator, encoded = data_url.partition(",")
        if not separator or ";base64" not in header:
            raise GeneratedImagePersistError("generated image data url is not base64 encoded")
        content_type = header.removeprefix("data:").split(";", 1)[0].strip().lower() or None
        try:
            return base64.b64decode(encoded), content_type
        except ValueError as exc:
            raise GeneratedImagePersistError("decode generated image data url failed") from exc

    def _resolve_extension(self, source_url: str, content_type: str | None, image_bytes: bytes = b"") -> str:
        if content_type:
            extension = self._CONTENT_TYPE_EXTENSIONS.get(content_type)
            if not extension and content_type not in self._GENERIC_CONTENT_TYPES:
                extension = mimetypes.guess_extension(content_type)
            if extension:
                return ".jpg" if extension == ".jpe" else extension
        bytes_extension = self._resolve_extension_from_bytes(image_bytes)
        if bytes_extension:
            return bytes_extension
        path_extension = Path(urlparse(source_url).path).suffix.lower()
        if path_extension in {".jpg", ".jpeg", ".png", ".webp", ".gif"}:
            return ".jpg" if path_extension == ".jpeg" else path_extension
        return ".png"

    @staticmethod
    def _resolve_extension_from_bytes(image_bytes: bytes) -> str | None:
        if image_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
            return ".png"
        if image_bytes.startswith(b"\xff\xd8\xff"):
            return ".jpg"
        if image_bytes.startswith((b"GIF87a", b"GIF89a")):
            return ".gif"
        if len(image_bytes) >= 12 and image_bytes.startswith(b"RIFF") and image_bytes[8:12] == b"WEBP":
            return ".webp"
        return None

    def _public_url(self, image_path: Path) -> str:
        relative_path = image_path.relative_to(self.output_dir).as_posix()
        return f"{self.public_base_url}/{relative_path}"


def _safe_source_url_for_result(source_url: str) -> str:
    if source_url.startswith("data:") and ";base64" in source_url[:128]:
        return "[inline-image-base64-omitted]"
    if len(source_url) > 2048:
        return source_url[:2032] + "...[truncated]"
    return source_url
