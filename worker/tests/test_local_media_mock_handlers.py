import json
import sys
import unittest
from pathlib import Path


WORKER_ROOT = Path(__file__).resolve().parents[1]
if str(WORKER_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKER_ROOT))

from handlers.image_generation_handler import ImageGenerationHandler
from handlers.video_generation_handler import VideoGenerationHandler
from providers import registry as provider_registry


class FakeVideoPersister:
    def find_existing_task_video(self, *, task_id):
        return None

    def persist_video_url(self, *, task_id, source_url):
        return {
            "url": f"/generated/video/{task_id}/video-1.mp4",
            "sourceUrl": source_url,
            "contentType": "video/mp4",
        }

    def persist_local_mock_video(self, *, task_id):
        return {
            "url": f"/generated/video/{task_id}/video-1.mp4",
            "sourceUrl": f"/generated/video/{task_id}/video-1.mp4",
            "contentType": "video/mp4",
        }


class FakeConstructedSeedanceClient:
    constructed_kwargs = None

    def __init__(self, **kwargs):
        FakeConstructedSeedanceClient.constructed_kwargs = kwargs

    def generate_video(self, **kwargs):
        return {
            "provider": "seedance",
            "model": kwargs.get("model"),
            "requestId": "seedance-config-test",
            "status": "SUCCESS",
            "videoUrl": "https://example.com/video.mp4",
            "resolution": kwargs.get("resolution"),
        }


class FakeBackend:
    def __init__(self, context):
        self.context = context
        self.processing = []
        self.successes = []
        self.failures = []

    def get_execution_context(self, task_id, trace_id=None):
        return self.context

    def mark_processing(self, task_id, *, progress=None, progress_message=None, trace_id=None):
        self.processing.append({"taskId": task_id, "progress": progress, "message": progress_message, "traceId": trace_id})
        return {}

    def mark_success(self, task_id, payload, trace_id=None):
        self.successes.append({"taskId": task_id, "payload": payload, "traceId": trace_id})
        return {}

    def mark_failed(self, task_id, payload, trace_id=None):
        self.failures.append({"taskId": task_id, "payload": payload, "traceId": trace_id})
        return {}


class LocalMediaMockHandlersTest(unittest.TestCase):
    def test_local_media_mock_provider_supports_image_and_video_capabilities(self):
        self.assertIn("IMAGE_GENERATION", provider_registry.provider_capabilities("local_media_mock"))
        self.assertIn("VIDEO_GENERATION", provider_registry.provider_capabilities("local_media_mock"))
        provider_registry.require_worker_ready("local_media_mock")

    def test_local_media_mock_image_handler_persists_png_without_external_client(self):
        import tempfile

        context = {
            "taskId": 7101,
            "traceId": "local-media-image",
            "status": "QUEUED",
            "toolCode": "local_mock_image_generator",
            "toolType": "IMAGE_GENERATION",
            "executionHandler": "IMAGE_GENERATION",
            "params": {"prompt": "acceptance image", "count": 1},
            "modelConfig": {
                "provider": "local_media_mock",
                "modelName": "local-media-mock",
                "capabilities": ["IMAGE_GENERATION", "VIDEO_GENERATION"],
            },
        }
        backend = FakeBackend(context)
        handler = ImageGenerationHandler(backend_client=backend)
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            handler.image_persister.output_dir = output_dir
            handler.image_persister.public_base_url = "/generated"

            result = handler.handle({"taskId": 7101, "traceId": "local-media-image", "__executionContext": context})

            self.assertEqual(result["status"], "SUCCESS", result)
            self.assertEqual(backend.failures, [])
            payload = backend.successes[0]["payload"]
            self.assertEqual(payload["resourceType"], "IMAGE")
            content = json.loads(payload["contentText"])
            self.assertEqual(content["provider"], "local_media_mock")
            self.assertEqual(content["images"][0]["url"], "/generated/images/7101/image-1.png")
            self.assertTrue((output_dir / "images" / "7101" / "image-1.png").read_bytes().startswith(b"\x89PNG"))

    def test_local_media_mock_video_handler_writes_playable_mp4_without_external_client(self):
        import tempfile

        context = {
            "taskId": 7201,
            "traceId": "local-media-video",
            "status": "QUEUED",
            "toolCode": "local_mock_video_generator",
            "toolType": "VIDEO_GENERATION",
            "executionHandler": "VIDEO_GENERATION",
            "params": {"prompt": "acceptance video", "duration": "1"},
            "modelConfig": {
                "provider": "local_media_mock",
                "modelName": "local-media-mock",
                "capabilities": ["IMAGE_GENERATION", "VIDEO_GENERATION"],
            },
        }
        backend = FakeBackend(context)
        handler = VideoGenerationHandler(backend_client=backend)
        with tempfile.TemporaryDirectory() as temp_dir:
            output_dir = Path(temp_dir)
            handler.video_persister.output_dir = output_dir
            handler.video_persister.public_base_url = "/generated"

            result = handler.handle({"taskId": 7201, "traceId": "local-media-video", "__executionContext": context})

            self.assertEqual(result["status"], "SUCCESS", result)
            self.assertEqual(backend.failures, [])
            payload = backend.successes[0]["payload"]
            self.assertEqual(payload["resourceType"], "VIDEO")
            content = json.loads(payload["contentText"])
            self.assertEqual(content["provider"], "local_media_mock")
            self.assertEqual(content["videos"][0]["url"], "/generated/video/7201/video-1.mp4")
            video_bytes = (output_dir / "video" / "7201" / "video-1.mp4").read_bytes()
            self.assertIn(b"ftyp", video_bytes[:64])

    def test_seedance_video_handler_uses_bound_model_config_credentials(self):
        import handlers.video_generation_handler as video_module

        context = {
            "taskId": 7301,
            "traceId": "seedance-video-config",
            "status": "QUEUED",
            "toolCode": "seedance_video",
            "toolType": "VIDEO_GENERATION",
            "executionHandler": "VIDEO_GENERATION",
            "params": {
                "prompt": "acceptance video",
                "duration": "5",
                "aspectRatio": "16:9",
                "resolution": "480p",
            },
            "modelConfig": {
                "provider": "seedance",
                "modelName": "configured-seedance-model",
                "baseUrl": "https://seedance-config.example",
                "apiKey": "configured-seedance-key",
                "timeoutSeconds": 123,
                "capabilities": ["VIDEO_GENERATION"],
            },
        }
        backend = FakeBackend(context)
        original_seedance_client = video_module.SeedanceVideoClient
        FakeConstructedSeedanceClient.constructed_kwargs = None
        video_module.SeedanceVideoClient = FakeConstructedSeedanceClient
        try:
            handler = VideoGenerationHandler(
                backend_client=backend,
                video_persister=FakeVideoPersister(),
            )
            result = handler.handle({"taskId": 7301, "traceId": "seedance-video-config", "__executionContext": context})
        finally:
            video_module.SeedanceVideoClient = original_seedance_client

        self.assertEqual(result["status"], "SUCCESS", result)
        self.assertEqual(
            FakeConstructedSeedanceClient.constructed_kwargs,
            {
                "base_url": "https://seedance-config.example",
                "api_key": "configured-seedance-key",
                "timeout_seconds": 123,
            },
        )
        self.assertEqual(backend.failures, [])
        self.assertEqual(backend.successes[0]["payload"]["resourceType"], "VIDEO")


if __name__ == "__main__":
    unittest.main()
