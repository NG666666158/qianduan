from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path


SCRIPT_PATH = Path(__file__).with_name("migration_cutover_smoke.py")
SPEC = importlib.util.spec_from_file_location("migration_cutover_smoke", SCRIPT_PATH)
assert SPEC and SPEC.loader
smoke = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = smoke
SPEC.loader.exec_module(smoke)


class MigrationCutoverSmokeTests(unittest.TestCase):
    def test_extract_media_url_from_generated_dict_payload(self) -> None:
        result = {"contentText": '{"imageUrl": "/generated/images/42/image-1.png"}'}

        self.assertEqual(smoke.extract_media_url(result), "/generated/images/42/image-1.png")

    def test_extract_media_url_from_list_payload(self) -> None:
        result = {"contentText": '["/generated/video/42/video-1.mp4"]'}

        self.assertEqual(smoke.extract_media_url(result), "/generated/video/42/video-1.mp4")

    def test_extract_media_url_from_plain_text(self) -> None:
        result = {"contentText": "/generated/images/42/image-1.png"}

        self.assertEqual(smoke.extract_media_url(result), "/generated/images/42/image-1.png")

    def test_extract_media_url_prefers_backend_generated_url_over_provider_url(self) -> None:
        result = {
            "contentText": '{"url": "https://provider.example/raw.png", "imageUrl": "/generated/images/42/image-1.png"}',
        }

        self.assertEqual(smoke.extract_media_url(result), "/generated/images/42/image-1.png")

    def test_extract_media_url_from_markdown_result_body(self) -> None:
        result = {
            "contentText": "\n".join(
                [
                    "## 数字人视频生成结果",
                    "- 最终成片：/generated/digital-human/42/final.mp4",
                    "- 原始视频链接：https://provider.example/raw.mp4",
                ]
            )
        }

        self.assertEqual(smoke.extract_media_url(result), "/generated/digital-human/42/final.mp4")

    def test_load_json_arg_requires_object(self) -> None:
        with self.assertRaises(smoke.SmokeError):
            smoke.load_json_arg("--image-params-json", "[1, 2, 3]")

    def test_load_json_arg_accepts_object(self) -> None:
        self.assertEqual(smoke.load_json_arg("--image-params-json", '{"prompt": "hello"}'), {"prompt": "hello"})

    def test_local_mock_tool_is_detected_from_code(self) -> None:
        self.assertTrue(smoke.is_local_mock_tool("local_mock_image_generator"))

    def test_local_mock_tool_is_detected_from_detail(self) -> None:
        detail = {"modelConfigName": "Local media mock", "executionHandler": "local_media_mock"}

        self.assertTrue(smoke.is_local_mock_tool("image_tool", detail))

    def test_real_tool_guard_rejects_mock_by_default(self) -> None:
        with self.assertRaises(smoke.SmokeError):
            smoke.require_real_tool("image", "local_mock_image_generator", {}, False)

    def test_real_tool_guard_allows_mock_when_explicit(self) -> None:
        smoke.require_real_tool("image", "local_mock_image_generator", {}, True)

    def test_real_tool_guard_accepts_ordinary_tool(self) -> None:
        smoke.require_real_tool("image", "production_image_tool", {"modelConfigName": "Volcano"}, False)

    def test_verify_task_publish_state_requires_detail_and_list_to_expose_post_id(self) -> None:
        class FakeClient:
            def __init__(self) -> None:
                self.calls: list[tuple[str, str, object]] = []

            def api(self, method: str, path: str, *, query: dict[str, object] | None = None, **_: object) -> object:
                self.calls.append((method, path, query))
                if path == "/api/v1/tasks/42":
                    return {"taskId": 42, "communityPostId": 99, "communityPromptVisible": True}
                if path == "/api/v1/tasks":
                    return {"list": [{"taskId": 42, "communityPostId": 99, "communityPromptVisible": True}]}
                raise AssertionError(path)

        state = smoke.SmokeState()

        smoke.verify_task_publish_state(FakeClient(), state, label="image", task_id=42, tool_code="image_tool", post_id=99)

        self.assertEqual(state.checks[-1]["name"], "task publish state restored")
        self.assertEqual(state.checks[-1]["postId"], 99)

    def test_verify_task_publish_state_rejects_missing_list_post_id(self) -> None:
        class FakeClient:
            def api(self, method: str, path: str, *, query: dict[str, object] | None = None, **_: object) -> object:
                if path == "/api/v1/tasks/42":
                    return {"taskId": 42, "communityPostId": 99}
                if path == "/api/v1/tasks":
                    return {"list": [{"taskId": 42}]}
                raise AssertionError(path)

        with self.assertRaises(smoke.SmokeError):
            smoke.verify_task_publish_state(FakeClient(), smoke.SmokeState(), label="image", task_id=42, tool_code="image_tool", post_id=99)

    def test_public_internal_api_block_check_accepts_nginx_404(self) -> None:
        class FakeClient:
            def __init__(self) -> None:
                self.paths: list[str] = []

            def fetch_status(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
                self.paths.append(path)
                return 404, "text/html", b""

        client = FakeClient()
        state = smoke.SmokeState()

        smoke.check_public_internal_api_blocked(client, state)

        self.assertEqual(client.paths, ["/api/internal/health"])
        self.assertEqual(state.checks[-1]["name"], "public internal API blocked")
        self.assertEqual(state.checks[-1]["status"], 404)

    def test_public_internal_api_block_check_rejects_public_success(self) -> None:
        class FakeClient:
            def fetch_status(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
                return 200, "application/json", b'{"status":"UP"}'

        with self.assertRaisesRegex(smoke.SmokeError, "/api/internal/health should be blocked with 404"):
            smoke.check_public_internal_api_blocked(FakeClient(), smoke.SmokeState())

    def test_resolve_ppt_download_url_rewrites_engine_file_paths_to_bff_proxy(self) -> None:
        self.assertEqual(
            smoke.resolve_ppt_download_url("/files/project-1/export.pptx", 7),
            "/api/v1/ppt/files/7/project-1/export.pptx",
        )
        self.assertEqual(
            smoke.resolve_ppt_download_url("files/project-1/export.pdf", 7),
            "/api/v1/ppt/files/7/project-1/export.pdf",
        )
        self.assertEqual(
            smoke.resolve_ppt_download_url("/api/v1/ppt/files/7/project-1/export.pptx", 7),
            "/api/v1/ppt/files/7/project-1/export.pptx",
        )
        self.assertEqual(
            smoke.resolve_ppt_download_url("https://engine.example/files/project-1/export.pptx", 7),
            "/api/v1/ppt/files/7/project-1/export.pptx",
        )

    def test_verify_ppt_download_fetches_file_and_records_result(self) -> None:
        class FakeClient:
            def __init__(self) -> None:
                self.paths: list[str] = []

            def fetch_authenticated_raw(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
                self.paths.append(path)
                return 200, "application/vnd.openxmlformats-officedocument.presentationml.presentation", b"PK\x03\x04pptx"

        client = FakeClient()
        state = smoke.SmokeState()

        smoke.verify_ppt_download(client, state, label="pptx", binding_id=7, download_url="/files/project-1/export.pptx")

        self.assertEqual(client.paths, ["/api/v1/ppt/files/7/project-1/export.pptx"])
        self.assertEqual(state.checks[-1]["name"], "ppt export download serves")
        self.assertEqual(state.checks[-1]["label"], "pptx")

    def test_verify_ppt_download_rejects_html_or_spa_fallback(self) -> None:
        class FakeClient:
            def fetch_authenticated_raw(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
                return 200, "text/html", b"<!doctype html><html></html>"

        with self.assertRaisesRegex(smoke.SmokeError, "returned HTML instead of a file"):
            smoke.verify_ppt_download(
                FakeClient(),
                smoke.SmokeState(),
                label="pptx",
                binding_id=7,
                download_url="/api/v1/ppt/files/7/project-1/export.pptx",
            )

    def test_verify_ppt_download_rejects_non_bff_external_urls(self) -> None:
        class FakeClient:
            def fetch_authenticated_raw(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
                raise AssertionError("external downloads should be rejected before fetch")

        with self.assertRaisesRegex(smoke.SmokeError, "must resolve to the authenticated PPT file proxy"):
            smoke.verify_ppt_download(
                FakeClient(),
                smoke.SmokeState(),
                label="pptx",
                binding_id=7,
                download_url="https://cdn.example/export.pptx",
            )

    def test_ppt_task_download_url_reads_progress_download_fields(self) -> None:
        self.assertEqual(
            smoke.extract_ppt_task_download_url({"progress": {"download_url": "/files/project-1/editable.pptx"}}),
            "/files/project-1/editable.pptx",
        )
        self.assertEqual(
            smoke.extract_ppt_task_download_url({"progress": {"downloadUrl": "/files/project-1/editable.pptx"}}),
            "/files/project-1/editable.pptx",
        )

    def test_generated_media_result_requires_backend_generated_path_for_cutover(self) -> None:
        with self.assertRaisesRegex(smoke.SmokeError, "must use /generated/ backend media"):
            smoke.require_backend_generated_media_url(
                "image",
                "https://provider.example/generated-image.png",
            )

        smoke.require_backend_generated_media_url("video", "/generated/video/42/video-1.mp4")

    def test_verify_task_event_stream_reads_sse_status_payload(self) -> None:
        class FakeClient:
            def fetch_authenticated_prefix(self, path: str, *, timeout: int = 30, max_bytes: int = 65536) -> tuple[int, str, bytes]:
                self.path = path
                self.timeout = timeout
                self.max_bytes = max_bytes
                return 200, "text/event-stream;charset=UTF-8", b'event: task-progress\ndata: {"status":"QUEUED"}\n\n'

        client = FakeClient()
        state = smoke.SmokeState()

        smoke.verify_task_event_stream(client, state, label="image", task_id=42)

        self.assertEqual(client.path, "/api/v1/tasks/42/events")
        self.assertEqual(client.max_bytes, 65536)
        self.assertEqual(state.checks[-1]["name"], "task status event stream")
        self.assertEqual(state.checks[-1]["label"], "image")
        self.assertEqual(state.checks[-1]["status"], "QUEUED")

    def test_client_fetch_authenticated_prefix_returns_after_first_sse_event(self) -> None:
        class FakeHeaders:
            def get(self, name: str, default: str = "") -> str:
                return "text/event-stream;charset=UTF-8" if name == "Content-Type" else default

        class FakeResponse:
            status = 200
            headers = FakeHeaders()

            def __init__(self) -> None:
                self.payload = bytearray(b'event: task-progress\ndata: {"status":"QUEUED"}\n\n')
                self.read_sizes: list[int] = []

            def __enter__(self) -> "FakeResponse":
                return self

            def __exit__(self, *_: object) -> None:
                return None

            def read(self, size: int = -1) -> bytes:
                self.read_sizes.append(size)
                if size == 65536:
                    raise TimeoutError("would wait for long-running SSE stream to close")
                if not self.payload:
                    return b""
                chunk_size = 1 if size in (-1, 0) else min(size, 1)
                chunk = self.payload[:chunk_size]
                del self.payload[:chunk_size]
                return bytes(chunk)

        response = FakeResponse()
        original_urlopen = smoke.urllib.request.urlopen
        smoke.urllib.request.urlopen = lambda *_args, **_kwargs: response
        try:
            client = smoke.Client("http://example.test")
            client.token = "token"

            status, content_type, body = client.fetch_authenticated_prefix("/api/v1/tasks/42/events")
        finally:
            smoke.urllib.request.urlopen = original_urlopen

        self.assertEqual(status, 200)
        self.assertIn("text/event-stream", content_type)
        self.assertEqual(body, b'event: task-progress\ndata: {"status":"QUEUED"}\n\n')
        self.assertNotIn(65536, response.read_sizes)

    def test_verify_task_event_stream_rejects_html_fallback(self) -> None:
        class FakeClient:
            def fetch_authenticated_prefix(self, path: str, *, timeout: int = 30, max_bytes: int = 65536) -> tuple[int, str, bytes]:
                return 200, "text/html", b"<!doctype html><html></html>"

        with self.assertRaisesRegex(smoke.SmokeError, "task event stream returned text/html"):
            smoke.verify_task_event_stream(FakeClient(), smoke.SmokeState(), label="video", task_id=42)

    def test_ppt_full_create_includes_template_style_for_image_generation(self) -> None:
        class FakeClient:
            def __init__(self) -> None:
                self.create_body: dict[str, object] | None = None

            def api(
                self,
                method: str,
                path: str,
                *,
                body: object = None,
                query: dict[str, object] | None = None,
                timeout: int = 30,
            ) -> object:
                if method == "POST" and path == "/api/v1/ppt/projects":
                    self.create_body = body if isinstance(body, dict) else None
                    raise RuntimeError("stop after create body capture")
                raise AssertionError((method, path, body, query, timeout))

        parser = smoke.build_parser()
        args = parser.parse_args(
            [
                "--run-ppt-full",
                "--ppt-template-style",
                "clean dark dashboard style",
            ]
        )
        client = FakeClient()

        with self.assertRaisesRegex(RuntimeError, "stop after create"):
            smoke.check_ppt_full(client, smoke.SmokeState(), args)

        self.assertIsNotNone(client.create_body)
        self.assertEqual(client.create_body["templateStyle"], "clean dark dashboard style")

    def test_ppt_full_can_enable_partial_editable_export_before_editable_task(self) -> None:
        class FakeClient:
            def __init__(self) -> None:
                self.calls: list[tuple[str, str, object, object]] = []

            def api(
                self,
                method: str,
                path: str,
                *,
                body: object = None,
                query: dict[str, object] | None = None,
                timeout: int = 30,
            ) -> object:
                self.calls.append((method, path, body, query))
                if method == "POST" and path == "/api/v1/ppt/projects":
                    return {"bindingId": 7, "projectId": "project-7"}
                if method == "GET" and path == "/api/v1/ppt/projects/7":
                    return {"pages": [{"id": "page-1"}]}
                if method == "POST" and path == "/api/v1/ppt/projects/7/generate/outline":
                    return {}
                if method == "POST" and path == "/api/v1/ppt/projects/7/generate/descriptions":
                    return {"taskId": "desc-task"}
                if method == "GET" and path == "/api/v1/ppt/projects/7/tasks/desc-task":
                    return {"status": "SUCCESS"}
                if method == "POST" and path == "/api/v1/ppt/projects/7/generate/images":
                    return {"taskId": "image-task"}
                if method == "GET" and path == "/api/v1/ppt/projects/7/tasks/image-task":
                    return {"status": "SUCCESS"}
                if method == "GET" and path.startswith("/api/v1/ppt/projects/7/export/"):
                    export_type = path.rsplit("/", 1)[-1]
                    return {"downloadUrl": f"/files/project-7/exports/cutover-smoke.{export_type}"}
                if method == "PUT" and path == "/api/v1/ppt/projects/7":
                    return {"bindingId": 7, "export_allow_partial": True}
                if method == "POST" and path == "/api/v1/ppt/projects/7/export/editable-pptx":
                    self.editable_index = len(self.calls) - 1
                    raise RuntimeError("stop after editable export submit")
                raise AssertionError((method, path, body, query, timeout))

            def fetch_authenticated_raw(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
                return 200, "application/vnd.openxmlformats-officedocument.presentationml.presentation", b"PK\x03\x04pptx"

        parser = smoke.build_parser()
        args = parser.parse_args(["--run-ppt-full", "--ppt-editable-allow-partial"])
        client = FakeClient()

        with self.assertRaisesRegex(RuntimeError, "stop after editable export submit"):
            smoke.check_ppt_full(client, smoke.SmokeState(), args)

        partial_update_index = client.calls.index(
            ("PUT", "/api/v1/ppt/projects/7", {"export_allow_partial": True}, None)
        )
        self.assertLess(partial_update_index, client.editable_index)

    def test_strict_cutover_example_uses_https_non_local_target(self) -> None:
        script_text = SCRIPT_PATH.read_text(encoding="utf-8")
        example_start = script_text.index("python scripts/migration_cutover_smoke.py")
        example_end = script_text.index("The script exits", example_start)
        strict_example = script_text[example_start:example_end]

        self.assertIn("--require-all-gates", strict_example)
        self.assertIn("--base-url https://<staging-or-production-domain>", strict_example)
        self.assertNotIn("--base-url http://127.0.0.1", strict_example)

    def test_require_all_gates_rejects_skipped_production_checks(self) -> None:
        parser = smoke.build_parser()
        try:
            args = parser.parse_args(["--require-all-gates", "--image-tool-code", "prod_image"])
        except SystemExit as exc:
            self.fail(f"--require-all-gates should be accepted by the CLI parser, exited {exc.code}")

        with self.assertRaisesRegex(
            smoke.SmokeError,
            "--image-params-json.*--video-tool-code.*--run-ppt-full.*--publish-media",
        ):
            smoke.validate_required_cutover_gates(args)

    def test_require_all_gates_accepts_complete_production_command_shape(self) -> None:
        parser = smoke.build_parser()
        try:
            args = parser.parse_args(
                [
                    "--base-url",
                    "https://staging.example.com",
                    "--require-all-gates",
                    "--image-tool-code",
                    "prod_image",
                    "--image-params-json",
                    '{"prompt":"image"}',
                    "--video-tool-code",
                    "prod_video",
                    "--video-params-json",
                    '{"prompt":"video"}',
                    "--publish-media",
                    "--run-ppt-full",
                ]
            )
        except SystemExit as exc:
            self.fail(f"--require-all-gates should be accepted by the CLI parser, exited {exc.code}")

        smoke.validate_required_cutover_gates(args)

    def test_require_all_gates_rejects_local_or_non_tls_base_url(self) -> None:
        parser = smoke.build_parser()
        common = [
            "--require-all-gates",
            "--image-tool-code",
            "prod_image",
            "--image-params-json",
            '{"prompt":"image"}',
            "--video-tool-code",
            "prod_video",
            "--video-params-json",
            '{"prompt":"video"}',
            "--publish-media",
            "--run-ppt-full",
        ]

        for base_url in ["http://127.0.0.1", "http://staging.example.com", "https://localhost"]:
            args = parser.parse_args(["--base-url", base_url, *common])
            with self.subTest(base_url=base_url):
                with self.assertRaisesRegex(smoke.SmokeError, "--require-all-gates requires an HTTPS non-local base URL"):
                    smoke.validate_required_cutover_gates(args)

    def test_require_all_gates_rejects_mock_tool_override(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args(
            [
                "--require-all-gates",
                "--image-tool-code",
                "prod_image",
                "--image-params-json",
                '{"prompt":"image"}',
                "--video-tool-code",
                "prod_video",
                "--video-params-json",
                '{"prompt":"video"}',
                "--publish-media",
                "--run-ppt-full",
                "--allow-mock-tools",
            ]
        )

        with self.assertRaisesRegex(smoke.SmokeError, "--allow-mock-tools"):
            smoke.validate_required_cutover_gates(args)

    def test_require_all_gates_rejects_partial_editable_pptx_override(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args(
            [
                "--base-url",
                "https://staging.example.com",
                "--require-all-gates",
                "--image-tool-code",
                "prod_image",
                "--image-params-json",
                '{"prompt":"image"}',
                "--video-tool-code",
                "prod_video",
                "--video-params-json",
                '{"prompt":"video"}',
                "--publish-media",
                "--run-ppt-full",
                "--ppt-editable-allow-partial",
            ]
        )

        with self.assertRaisesRegex(smoke.SmokeError, "--ppt-editable-allow-partial"):
            smoke.validate_required_cutover_gates(args)

    def test_smoke_summary_marks_baseline_with_skips_as_not_approval_ready(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args([])
        state = smoke.SmokeState()
        state.pass_check("api health")
        state.skip_check("real image provider task", "missing real provider")

        summary = smoke.build_summary(True, state, args)

        self.assertEqual(summary["ok"], True)
        self.assertEqual(summary["approvalReady"], False)
        self.assertEqual(summary["approvalMode"], "baseline")
        self.assertEqual(
            summary["pendingProductionGates"],
            [
                "real image provider task",
                "real video provider task",
                "media publish verification",
                "real PPT generation/export",
            ],
        )

    def test_baseline_run_reports_omitted_media_publish_gate_as_pending(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args([])
        state = smoke.SmokeState()

        summary = smoke.build_summary(True, state, args)

        self.assertIn(
            "media publish verification",
            summary["pendingProductionGates"],
        )

    def test_pending_production_gates_use_stable_canonical_order(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args([])
        state = smoke.SmokeState()
        state.skip_check("real image provider task", "missing real provider")
        state.skip_check("real video provider task", "missing real provider")
        state.skip_check("real PPT generation/export", "missing PPT provider")

        self.assertEqual(
            smoke.build_summary(True, state, args)["pendingProductionGates"],
            [
                "real image provider task",
                "real video provider task",
                "media publish verification",
                "real PPT generation/export",
            ],
        )

    def test_pending_production_gates_preserve_unknown_skip_order_after_canonical_gates(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args([])
        state = smoke.SmokeState()
        state.skip_check("z future provider gate", "missing")
        state.skip_check("a future provider gate", "missing")

        self.assertEqual(
            smoke.build_summary(True, state, args)["pendingProductionGates"],
            [
                "real image provider task",
                "real video provider task",
                "media publish verification",
                "real PPT generation/export",
                "z future provider gate",
                "a future provider gate",
            ],
        )

    def test_smoke_summary_marks_strict_success_as_approval_ready(self) -> None:
        parser = smoke.build_parser()
        args = parser.parse_args(
            [
                "--base-url",
                "https://staging.example.com",
                "--require-all-gates",
                "--image-tool-code",
                "prod_image",
                "--image-params-json",
                '{"prompt":"image"}',
                "--video-tool-code",
                "prod_video",
                "--video-params-json",
                '{"prompt":"video"}',
                "--publish-media",
                "--run-ppt-full",
            ]
        )
        state = smoke.SmokeState()
        state.pass_check("api health")

        summary = smoke.build_summary(True, state, args)

        self.assertEqual(summary["ok"], True)
        self.assertEqual(summary["approvalReady"], True)
        self.assertEqual(summary["approvalMode"], "strict")
        self.assertEqual(summary["pendingProductionGates"], [])


if __name__ == "__main__":
    unittest.main()
