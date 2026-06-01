import sys
import unittest
from pathlib import Path


WORKER_ROOT = Path(__file__).resolve().parents[1]
if str(WORKER_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKER_ROOT))

from client.siliconflow_video_client import SiliconFlowVideoClient


class CapturingSiliconFlowClient(SiliconFlowVideoClient):
    def __init__(self):
        super().__init__(base_url="https://api.example.test", api_key="test-key")
        self.last_path = ""
        self.last_payload = {}

    def _post(self, path, payload):
        self.last_path = path
        self.last_payload = payload
        return {"data": [{"url": "https://cdn.example.test/generated.png"}]}


class SiliconFlowImageClientTest(unittest.TestCase):
    def test_generate_images_sends_explicit_batch_size_for_single_image(self):
        client = CapturingSiliconFlowClient()

        urls = client.generate_images(
            prompt="one image",
            model="Tongyi-MAI/Z-Image-Turbo",
            image_size="1024x1024",
            batch_size=1,
        )

        self.assertEqual(urls, ["https://cdn.example.test/generated.png"])
        self.assertEqual(client.last_path, "/v1/images/generations")
        self.assertEqual(client.last_payload["batch_size"], 1)


if __name__ == "__main__":
    unittest.main()
