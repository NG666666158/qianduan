import sys
import unittest
from pathlib import Path


WORKER_ROOT = Path(__file__).resolve().parents[1]
if str(WORKER_ROOT) not in sys.path:
    sys.path.insert(0, str(WORKER_ROOT))

from client.seedance_video_client import SeedanceVideoClient


class SeedanceVideoClientTest(unittest.TestCase):
    def test_audio_payload_sends_data_url_as_audio_url(self):
        data_url = "data:audio/mpeg;base64,ZmFrZQ=="

        payload = SeedanceVideoClient._audio_payload(data_url)

        self.assertEqual(
            payload,
            {
                "type": "audio_url",
                "audio_url": {"url": data_url},
            },
        )

    def test_build_payload_marks_image_and_audio_as_reference_media_when_combined(self):
        client = SeedanceVideoClient(api_key="test-key")

        payload = client._build_payload(
            prompt="Create a presenter video",
            image_size="854x480",
            negative_prompt="",
            model="seedance-test",
            image="https://example.com/avatar.png",
            audio_data_url="data:audio/mpeg;base64,ZmFrZQ==",
            seed=None,
            duration="5 seconds",
            aspect_ratio="16:9",
            resolution="480p",
        )

        self.assertEqual(
            payload["content"],
            [
                {"type": "text", "text": "Create a presenter video"},
                {
                    "type": "image_url",
                    "image_url": {"url": "https://example.com/avatar.png"},
                    "role": "reference_image",
                },
                {
                    "type": "audio_url",
                    "audio_url": {"url": "data:audio/mpeg;base64,ZmFrZQ=="},
                    "role": "reference_audio",
                },
            ],
        )

    def test_build_payload_keeps_image_as_first_frame_without_audio_reference(self):
        client = SeedanceVideoClient(api_key="test-key")

        payload = client._build_payload(
            prompt="Animate this image",
            image_size="854x480",
            negative_prompt="",
            model="seedance-test",
            image="https://example.com/keyframe.png",
            audio_data_url="",
            seed=None,
            duration="5 seconds",
            aspect_ratio="16:9",
            resolution="480p",
        )

        self.assertEqual(
            payload["content"],
            [
                {"type": "text", "text": "Animate this image"},
                {"type": "image_url", "image_url": {"url": "https://example.com/keyframe.png"}},
            ],
        )


if __name__ == "__main__":
    unittest.main()
