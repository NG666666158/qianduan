import json
import sys
import unittest
from pathlib import Path


WORKER_ROOT = Path(__file__).resolve().parents[1]
if str(WORKER_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKER_ROOT))

from handlers.image_generation_handler import ImageGenerationHandler


class FakeBackend:
    def __init__(self):
        self.success_payload = None
        self.processing_updates = []

    def get_execution_context(self, task_id, trace_id=None):
        return {
            "taskId": task_id,
            "traceId": trace_id,
            "status": "QUEUED",
            "params": {
                "prompt": "four neon cats",
                "outputCount": 3,
            },
            "modelConfig": {
                "provider": "siliconflow_images",
                "modelName": "Tongyi-MAI/Z-Image-Turbo",
                "apiKey": "test-key",
            },
            "fields": [],
        }

    def mark_processing(self, task_id, *, progress, progress_message, trace_id=None):
        self.processing_updates.append((task_id, progress, progress_message, trace_id))

    def mark_success(self, task_id, payload, trace_id=None):
        self.success_payload = payload

    def mark_failed(self, task_id, payload, trace_id=None):
        raise AssertionError(f"task should not fail: {payload}")


class FakeImageClient:
    def __init__(self):
        self.last_request = None
        self.last_usage = {"promptTokens": 7, "completionTokens": 0}

    def generate_images(self, **kwargs):
        self.last_request = kwargs
        return [
            "https://cdn.example.test/1.png",
            "https://cdn.example.test/2.png",
            "https://cdn.example.test/3.png",
            "https://cdn.example.test/extra.png",
        ]


class FakePersister:
    def __init__(self):
        self.urls = []

    def persist_images(self, *, task_id, urls):
        self.urls = list(urls)
        return [{"url": f"/generated/{task_id}/{index}.png", "sourceUrl": url} for index, url in enumerate(urls, start=1)]


class ImageGenerationHandlerTest(unittest.TestCase):
    def test_output_count_alias_controls_batch_size_and_crops_extra_provider_images(self):
        backend = FakeBackend()
        image_client = FakeImageClient()
        persister = FakePersister()
        handler = ImageGenerationHandler(
            backend_client=backend,
            image_client=image_client,
            image_persister=persister,
        )

        result = handler.handle({"taskId": 9001, "traceId": "trace-1"})

        self.assertEqual(result["status"], "SUCCESS")
        self.assertEqual(image_client.last_request["batch_size"], 3)
        self.assertEqual(persister.urls, [
            "https://cdn.example.test/1.png",
            "https://cdn.example.test/2.png",
            "https://cdn.example.test/3.png",
        ])
        self.assertEqual(backend.success_payload["billableUnits"], 3)
        content = json.loads(backend.success_payload["contentText"])
        self.assertEqual(len(content["images"]), 3)


if __name__ == "__main__":
    unittest.main()
