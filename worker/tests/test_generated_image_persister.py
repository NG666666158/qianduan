import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import requests


WORKER_ROOT = Path(__file__).resolve().parents[1]
if str(WORKER_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKER_ROOT))

from handlers.generated_image_persister import GeneratedImagePersister


PNG_BYTES = (
    b"\x89PNG\r\n\x1a\n"
    b"\x00\x00\x00\rIHDR"
    b"\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00"
    b"\x1f\x15\xc4\x89"
    b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01"
    b"\r\n-\xb4"
    b"\x00\x00\x00\x00IEND\xaeB`\x82"
)


class OctetStreamPngPersister(GeneratedImagePersister):
    def _read_image(self, source_url: str) -> tuple[bytes, str | None]:
        return PNG_BYTES, "application/octet-stream"


class GeneratedImagePersisterTest(unittest.TestCase):
    def test_persist_images_detects_png_bytes_when_provider_uses_octet_stream(self):
        persister = OctetStreamPngPersister()
        with tempfile.TemporaryDirectory() as temp_dir:
            persister.output_dir = Path(temp_dir)
            persister.public_base_url = "/generated"

            result = persister.persist_images(
                task_id=8101,
                urls=["https://provider.example.com/generated-image"],
            )

            self.assertEqual(result[0]["url"], "/generated/images/8101/image-1.png")
            self.assertTrue((Path(temp_dir) / "images" / "8101" / "image-1.png").exists())

    def test_download_retries_temporary_provider_url_after_transient_ssl_error(self):
        class FakeResponse:
            headers = {"Content-Type": "image/png"}

            def __enter__(self):
                return self

            def __exit__(self, exc_type, exc, tb):
                return False

            def raise_for_status(self):
                return None

            def iter_content(self, chunk_size):
                yield PNG_BYTES

        calls = []

        def fake_get(*args, **kwargs):
            calls.append((args, kwargs))
            if len(calls) == 1:
                raise requests.exceptions.SSLError("temporary eof")
            return FakeResponse()

        persister = GeneratedImagePersister()
        with (
            patch("handlers.generated_image_persister.requests.get", side_effect=fake_get),
            patch("handlers.generated_image_persister.time.sleep"),
        ):
            image_bytes, content_type = persister._download("https://s3.siliconflow.cn/temporary/outputs/test.png")

        self.assertEqual(image_bytes, PNG_BYTES)
        self.assertEqual(content_type, "image/png")
        self.assertEqual(len(calls), 2)
        self.assertEqual(calls[1][1]["headers"]["Connection"], "close")


if __name__ == "__main__":
    unittest.main()
