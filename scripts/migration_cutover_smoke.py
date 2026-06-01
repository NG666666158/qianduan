"""Cutover smoke checks for the qianduan user-web migration.

This script is intentionally conservative. By default it verifies only the
shared production contracts that are safe everywhere: web routes, health,
login, account, tool listing, generated-media routing shape, community list,
PPT workspace metadata, and public blocking of internal APIs.

To prove the remaining production gates from
docs/superpowers/plans/2026-05-31-qianduan-user-web-migration.md, run it with
real production/staging tool codes and task parameters:

    python scripts/migration_cutover_smoke.py ^
      --base-url https://<staging-or-production-domain> ^
      --account user1 --password 123456 ^
      --require-all-gates ^
      --image-tool-code real_image_tool ^
      --image-params-json "{\"prompt\":\"migration smoke image\"}" ^
      --video-tool-code real_video_tool ^
      --video-params-json "{\"prompt\":\"migration smoke video\"}" ^
      --publish-media ^
      --run-ppt-full

The script exits non-zero when an explicitly requested gate fails. Skipped
production-only checks are reported in the JSON summary and should not be
counted as cutover approval. Use --require-all-gates for staging/production
approval runs; it fails fast unless image, video, media publish, and full PPT
checks are all enabled, and it cannot be combined with --allow-mock-tools.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from typing import Any


TERMINAL_TASK_STATUSES = {"SUCCESS", "FAILED", "TIMEOUT", "CANCELLED"}
SUCCESS_TASK_STATUS = "SUCCESS"
LOCAL_MOCK_MARKERS = ("local_mock_", "local_media_mock", "local media mock", "mock_text_generation")


@dataclass
class SmokeState:
    checks: list[dict[str, Any]] = field(default_factory=list)
    skipped: list[dict[str, Any]] = field(default_factory=list)
    created_tasks: list[int] = field(default_factory=list)
    created_posts: list[int] = field(default_factory=list)
    created_ppt_bindings: list[int] = field(default_factory=list)

    def pass_check(self, name: str, **details: Any) -> None:
        self.checks.append({"name": name, "ok": True, **details})

    def skip_check(self, name: str, reason: str, **details: Any) -> None:
        self.skipped.append({"name": name, "reason": reason, **details})


class SmokeError(RuntimeError):
    pass


class Client:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.token: str | None = None

    def url(self, path: str, query: dict[str, Any] | None = None) -> str:
        if path.startswith("http://") or path.startswith("https://"):
            target = path
        else:
            target = f"{self.base_url}{path if path.startswith('/') else '/' + path}"
        if query:
            clean = {k: v for k, v in query.items() if v is not None}
            if clean:
                target += "?" + urllib.parse.urlencode(clean)
        return target

    def request(
        self,
        method: str,
        path: str,
        *,
        body: Any = None,
        token: str | None = None,
        query: dict[str, Any] | None = None,
        timeout: int = 30,
    ) -> Any:
        headers = {"Accept": "application/json"}
        data = None
        if body is not None:
            headers["Content-Type"] = "application/json"
            data = json.dumps(body).encode("utf-8")
        bearer = token if token is not None else self.token
        if bearer:
            headers["Authorization"] = f"Bearer {bearer}"
        request = urllib.request.Request(self.url(path, query), data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read()
                text = raw.decode("utf-8", errors="replace")
                return json.loads(text) if text else {}
        except urllib.error.HTTPError as exc:
            text = exc.read().decode("utf-8", errors="replace")
            raise SmokeError(f"HTTP {exc.code} {method} {path}: {text}") from exc

    def api(
        self,
        method: str,
        path: str,
        *,
        body: Any = None,
        query: dict[str, Any] | None = None,
        timeout: int = 30,
    ) -> Any:
        payload = self.request(method, path, body=body, query=query, timeout=timeout)
        if payload.get("code") != "SUCCESS":
            raise SmokeError(f"{method} {path} returned {payload.get('code')}: {payload.get('message')}")
        return payload.get("data")

    def fetch_raw(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
        request = urllib.request.Request(self.url(path), method="GET")
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()

    def fetch_authenticated_raw(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
        headers = {"Accept": "*/*"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = urllib.request.Request(self.url(path), headers=headers, method="GET")
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.headers.get("Content-Type", ""), response.read()

    def fetch_authenticated_prefix(self, path: str, *, timeout: int = 30, max_bytes: int = 65536) -> tuple[int, str, bytes]:
        headers = {"Accept": "*/*"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        request = urllib.request.Request(self.url(path), headers=headers, method="GET")
        with urllib.request.urlopen(request, timeout=timeout) as response:
            content_type = response.headers.get("Content-Type", "")
            if "text/event-stream" not in content_type.lower():
                return response.status, content_type, response.read(max_bytes)
            chunks: list[bytes] = []
            total = 0
            while total < max_bytes:
                chunk = response.read(1)
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
                body = b"".join(chunks)
                if b"\n\n" in body or b"\r\n\r\n" in body:
                    return response.status, content_type, body
            return response.status, content_type, b"".join(chunks)

    def fetch_status(self, path: str, *, timeout: int = 30) -> tuple[int, str, bytes]:
        request = urllib.request.Request(self.url(path), method="GET")
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                return response.status, response.headers.get("Content-Type", ""), response.read()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.headers.get("Content-Type", ""), exc.read()


def load_json_arg(label: str, raw: str | None) -> dict[str, Any] | None:
    if not raw:
        return None
    try:
        value = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise SmokeError(f"{label} is not valid JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise SmokeError(f"{label} must decode to a JSON object")
    return value


def require(condition: bool, message: str) -> None:
    if not condition:
        raise SmokeError(message)


def is_local_mock_tool(tool_code: str, detail: dict[str, Any] | None = None) -> bool:
    values = [tool_code]
    if detail:
        for key in [
            "toolCode",
            "toolName",
            "modelConfigName",
            "modelName",
            "executionHandler",
            "configNote",
            "description",
        ]:
            value = detail.get(key)
            if isinstance(value, str):
                values.append(value)
    haystack = " ".join(values).lower()
    return any(marker in haystack for marker in LOCAL_MOCK_MARKERS)


def require_real_tool(label: str, tool_code: str, detail: dict[str, Any], allow_mock_tools: bool) -> None:
    if allow_mock_tools:
        return
    if is_local_mock_tool(tool_code, detail):
        raise SmokeError(
            f"{label} tool {tool_code!r} is a local mock tool. "
            "Use --allow-mock-tools only for local rehearsal; do not count it as production cutover approval."
        )


def validate_required_cutover_gates(args: argparse.Namespace) -> None:
    if not getattr(args, "require_all_gates", False):
        return
    if args.allow_mock_tools:
        raise SmokeError("--require-all-gates cannot be combined with --allow-mock-tools")
    if getattr(args, "ppt_editable_allow_partial", False):
        raise SmokeError(
            "--require-all-gates cannot be combined with --ppt-editable-allow-partial; "
            "configure a real VLM caption model for strict editable PPTX approval"
        )
    missing: list[str] = []
    for flag in [
        "--image-tool-code",
        "--image-params-json",
        "--video-tool-code",
        "--video-params-json",
    ]:
        attr = flag.removeprefix("--").replace("-", "_")
        if not getattr(args, attr, None):
            missing.append(flag)
    if not args.run_ppt_full:
        missing.append("--run-ppt-full")
    if not args.publish_media:
        missing.append("--publish-media")
    if missing:
        raise SmokeError(
            "--require-all-gates needs every production gate enabled; missing "
            + ", ".join(missing)
        )
    parsed_base_url = urllib.parse.urlparse(args.base_url)
    local_hosts = {"localhost", "127.0.0.1", "::1"}
    if parsed_base_url.scheme != "https" or (parsed_base_url.hostname or "").lower() in local_hosts:
        raise SmokeError("--require-all-gates requires an HTTPS non-local base URL")


def login(client: Client, account: str, password: str, state: SmokeState) -> None:
    data = client.api("POST", "/api/v1/auth/login", body={"account": account, "password": password})
    token = data.get("accessToken") or data.get("token")
    require(isinstance(token, str) and token, "login response did not include a token")
    client.token = token
    me = client.api("GET", "/api/v1/users/me")
    state.pass_check("login and current user", userId=me.get("id"), username=me.get("username"))
    credit = client.api("GET", "/api/v1/credits/account")
    state.pass_check("credit account", available=credit.get("available"), totalGranted=credit.get("totalGranted"))
    client.api("GET", "/api/v1/ppt/projects")
    state.pass_check("ppt project list")


def check_public_routes(client: Client, state: SmokeState) -> None:
    for path in ["/", "/home", "/create", "/tool", "/video", "/image", "/assets"]:
        status, content_type, body = client.fetch_raw(path, timeout=20)
        require(status == 200, f"{path} returned status {status}")
        require(body, f"{path} returned empty body")
        state.pass_check("route serves HTML", path=path, contentType=content_type, bytes=len(body))


def check_base_api(client: Client, state: SmokeState) -> None:
    health = client.request("GET", "/api/health")
    state.pass_check("api health", payload=health)
    tools = client.api("GET", "/api/v1/tools", query={"pageNo": 1, "pageSize": 12})
    tool_list = tools.get("list") if isinstance(tools, dict) else []
    require(isinstance(tool_list, list) and tool_list, "tool list is empty")
    state.pass_check("backend tool list", count=len(tool_list))
    client.api("GET", "/api/v1/community/posts", query={"pageNo": 1, "pageSize": 3})
    state.pass_check("community list")


def check_public_internal_api_blocked(client: Client, state: SmokeState) -> None:
    status, content_type, body = client.fetch_status("/api/internal/health", timeout=20)
    require(status == 404, f"/api/internal/health should be blocked with 404, got {status}")
    state.pass_check(
        "public internal API blocked",
        path="/api/internal/health",
        status=status,
        contentType=content_type,
        bytes=len(body),
    )


def poll_task(client: Client, task_id: int, timeout_seconds: int) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_seconds
    latest: dict[str, Any] | None = None
    while time.monotonic() <= deadline:
        latest = client.api("GET", f"/api/v1/tasks/{task_id}/status")
        if latest.get("status") in TERMINAL_TASK_STATUSES:
            return latest
        time.sleep(2)
    raise SmokeError(f"task {task_id} did not reach terminal status within {timeout_seconds}s; latest={latest}")


def extract_media_url(result: dict[str, Any] | None) -> str | None:
    if not result:
        return None
    text = result.get("contentText")
    if not isinstance(text, str) or not text:
        return None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        parsed = None
    candidates: list[str] = []
    if isinstance(parsed, str):
        candidates.append(parsed)
    elif isinstance(parsed, list):
        candidates.extend(str(item) for item in parsed if isinstance(item, str))
    elif isinstance(parsed, dict):
        for key in ["url", "imageUrl", "videoUrl", "audioUrl", "downloadUrl", "src"]:
            value = parsed.get(key)
            if isinstance(value, str):
                candidates.append(value)
        for key in ["images", "videos", "files", "items"]:
            value = parsed.get(key)
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, str):
                        candidates.append(item)
                    elif isinstance(item, dict):
                        for nested_key in ["url", "src", "downloadUrl"]:
                            nested = item.get(nested_key)
                            if isinstance(nested, str):
                                candidates.append(nested)
    if text.startswith("/generated/") or text.startswith("http"):
        candidates.append(text)
    candidates.extend(
        match.group(0)
        for match in re.finditer(r"/generated/[^\s\"'<>`),，。；;]+", text)
    )
    return (
        next((item for item in candidates if item.startswith("/generated/")), None)
        or next((item for item in candidates if item.startswith("http")), None)
    )


def verify_task_publish_state(
    client: Client,
    state: SmokeState,
    *,
    label: str,
    task_id: int,
    tool_code: str,
    post_id: int,
) -> None:
    detail = client.api("GET", f"/api/v1/tasks/{task_id}")
    require(
        detail.get("communityPostId") == post_id,
        f"{label} task detail did not expose communityPostId {post_id}: {detail.get('communityPostId')}",
    )
    tasks = client.api("GET", "/api/v1/tasks", query={"pageNo": 1, "pageSize": 10, "toolCode": tool_code})
    task_row = next(
        (
            item
            for item in tasks.get("list", [])
            if isinstance(item, dict) and item.get("taskId") == task_id
        ),
        None,
    )
    require(isinstance(task_row, dict), f"{label} task {task_id} was not present in task list after publish")
    require(
        task_row.get("communityPostId") == post_id,
        f"{label} task list row did not expose communityPostId {post_id}: {task_row.get('communityPostId')}",
    )
    state.pass_check("task publish state restored", label=label, taskId=task_id, postId=post_id)


def require_backend_generated_media_url(label: str, media_url: str) -> None:
    require(
        media_url.startswith("/generated/"),
        f"{label} generated media must use /generated/ backend media, got {media_url}",
    )


def extract_sse_data_payload(body: bytes) -> dict[str, Any] | None:
    text = body.decode("utf-8", errors="replace")
    for event in text.split("\n\n"):
        data_lines = []
        for line in event.splitlines():
            if line.startswith("data:"):
                data_lines.append(line.removeprefix("data:").strip())
        if not data_lines:
            continue
        data = "\n".join(data_lines)
        try:
            parsed = json.loads(data)
        except json.JSONDecodeError:
            continue
        if isinstance(parsed, dict):
            return parsed
    return None


def verify_task_event_stream(client: Client, state: SmokeState, *, label: str, task_id: int) -> None:
    status, content_type, body = client.fetch_authenticated_prefix(f"/api/v1/tasks/{task_id}/events", timeout=20)
    require(status == 200, f"{label} task event stream returned status {status}")
    require("text/event-stream" in content_type.lower(), f"{label} task event stream returned {content_type}")
    payload = extract_sse_data_payload(body)
    require(isinstance(payload, dict), f"{label} task event stream did not include a JSON data payload")
    stream_status = payload.get("status")
    require(isinstance(stream_status, str) and stream_status, f"{label} task event stream payload missed status")
    state.pass_check("task status event stream", label=label, taskId=task_id, status=stream_status)


def create_and_verify_task(
    client: Client,
    state: SmokeState,
    *,
    label: str,
    tool_code: str,
    params: dict[str, Any],
    timeout_seconds: int,
    publish: bool,
    allow_mock_tools: bool,
) -> None:
    detail = client.api("GET", f"/api/v1/tools/{urllib.parse.quote(tool_code)}")
    require(detail.get("status") == "ONLINE", f"{label} tool {tool_code} is not ONLINE")
    require_real_tool(label, tool_code, detail, allow_mock_tools)
    create = client.api(
        "POST",
        "/api/v1/tasks",
        body={"toolCode": tool_code, "params": params, "clientRequestId": f"cutover-{label}-{int(time.time())}"},
    )
    task_id = int(create.get("taskId"))
    state.created_tasks.append(task_id)
    verify_task_event_stream(client, state, label=label, task_id=task_id)
    status = poll_task(client, task_id, timeout_seconds)
    require(status.get("status") == SUCCESS_TASK_STATUS, f"{label} task {task_id} ended as {status}")
    detail = client.api("GET", f"/api/v1/tasks/{task_id}")
    media_url = extract_media_url(detail.get("result"))
    require(media_url, f"{label} task {task_id} did not expose a media URL in its result")
    require_backend_generated_media_url(label, media_url)
    raw_status, content_type, body = client.fetch_raw(media_url)
    require(raw_status == 200 and body, f"{label} generated media {media_url} was not served")
    state.pass_check(
        "generated media serves",
        label=label,
        taskId=task_id,
        url=media_url,
        contentType=content_type,
        bytes=len(body),
    )
    tasks = client.api("GET", "/api/v1/tasks", query={"pageNo": 1, "pageSize": 10, "toolCode": tool_code})
    listed_ids = [item.get("taskId") for item in tasks.get("list", []) if isinstance(item, dict)]
    require(task_id in listed_ids, f"{label} task {task_id} was not present in task list")
    state.pass_check("task creation and listing", label=label, taskId=task_id, mediaUrl=media_url)
    if publish:
        post = client.api(
            "POST",
            "/api/v1/community/posts",
            body={"taskId": task_id, "title": f"Cutover {label} smoke", "promptVisible": True},
        )
        post_id = int(post.get("id"))
        state.created_posts.append(post_id)
        client.api("GET", f"/api/v1/community/posts/{post_id}")
        verify_task_publish_state(client, state, label=label, task_id=task_id, tool_code=tool_code, post_id=post_id)
        state.pass_check("community publish detail", label=label, postId=post_id, taskId=task_id)


def poll_ppt_task(client: Client, binding_id: int, task_id: str, timeout_seconds: int) -> dict[str, Any]:
    deadline = time.monotonic() + timeout_seconds
    latest: dict[str, Any] | None = None
    while time.monotonic() <= deadline:
        latest = client.api("GET", f"/api/v1/ppt/projects/{binding_id}/tasks/{urllib.parse.quote(task_id)}")
        status = str(latest.get("status") or "").upper()
        if status in {"SUCCESS", "FAILED", "CANCELLED", "TIMEOUT", "COMPLETED"}:
            return latest
        time.sleep(2)
    raise SmokeError(f"ppt task {task_id} did not finish within {timeout_seconds}s; latest={latest}")


def resolve_ppt_download_url(download_url: str, binding_id: int) -> str:
    value = download_url.strip()
    if value.startswith("http://") or value.startswith("https://"):
        parsed = urllib.parse.urlparse(value)
        if parsed.path.startswith("/files/"):
            return f"/api/v1/ppt/files/{binding_id}/{parsed.path.removeprefix('/files/')}"
        return value
    if value.startswith("/api/v1/ppt/files/"):
        return value
    if value.startswith("/files/"):
        return f"/api/v1/ppt/files/{binding_id}/{value.removeprefix('/files/')}"
    if value.startswith("files/"):
        return f"/api/v1/ppt/files/{binding_id}/{value.removeprefix('files/')}"
    return value


def extract_ppt_task_download_url(task_status: dict[str, Any]) -> str | None:
    progress = task_status.get("progress")
    if not isinstance(progress, dict):
        return None
    for key in ["download_url", "downloadUrl"]:
        value = progress.get(key)
        if isinstance(value, str) and value.strip():
            return value.strip()
    return None


def verify_ppt_download(
    client: Client,
    state: SmokeState,
    *,
    label: str,
    binding_id: int,
    download_url: str,
) -> None:
    resolved_url = resolve_ppt_download_url(download_url, binding_id)
    require(
        urllib.parse.urlparse(resolved_url).path.startswith("/api/v1/ppt/files/"),
        f"ppt {label} download {resolved_url} must resolve to the authenticated PPT file proxy",
    )
    status, content_type, body = client.fetch_authenticated_raw(resolved_url, timeout=120)
    require(status == 200, f"ppt {label} download {resolved_url} returned status {status}")
    require(body, f"ppt {label} download {resolved_url} returned empty body")
    lower_content_type = content_type.lower()
    head = body[:128].lstrip().lower()
    if "text/html" in lower_content_type or head.startswith(b"<!doctype html") or head.startswith(b"<html"):
        raise SmokeError(f"ppt {label} download {resolved_url} returned HTML instead of a file")
    state.pass_check(
        "ppt export download serves",
        label=label,
        bindingId=binding_id,
        url=resolved_url,
        contentType=content_type,
        bytes=len(body),
    )


def check_ppt_full(client: Client, state: SmokeState, args: argparse.Namespace) -> None:
    project = client.api(
        "POST",
        "/api/v1/ppt/projects",
        body={
            "toolCode": args.ppt_tool_code,
            "creationType": args.ppt_creation_type,
            "ideaPrompt": args.ppt_idea_prompt,
            "title": args.ppt_title,
            "templateStyle": args.ppt_template_style,
            "imageAspectRatio": args.ppt_aspect_ratio,
            "clientRequestId": f"cutover-ppt-{int(time.time())}",
        },
        timeout=60,
    )
    binding_id = int(project.get("bindingId"))
    state.created_ppt_bindings.append(binding_id)
    client.api("GET", f"/api/v1/ppt/projects/{binding_id}", timeout=60)
    state.pass_check("ppt create and detail", bindingId=binding_id, projectId=project.get("projectId"))

    client.api("POST", f"/api/v1/ppt/projects/{binding_id}/generate/outline", body={}, timeout=120)
    detail = client.api("GET", f"/api/v1/ppt/projects/{binding_id}", timeout=60)
    pages = detail.get("pages") if isinstance(detail, dict) else None
    require(isinstance(pages, list) and pages, "ppt outline generation did not create pages")
    state.pass_check("ppt outline generation", bindingId=binding_id, pageCount=len(pages))

    descriptions = client.api("POST", f"/api/v1/ppt/projects/{binding_id}/generate/descriptions", timeout=60)
    desc_task_id = descriptions.get("taskId")
    require(isinstance(desc_task_id, str) and desc_task_id, "ppt descriptions did not return taskId")
    desc_status = poll_ppt_task(client, binding_id, desc_task_id, args.task_timeout)
    require(str(desc_status.get("status")).upper() in {"SUCCESS", "COMPLETED"}, f"ppt descriptions failed: {desc_status}")
    state.pass_check("ppt description generation", bindingId=binding_id, taskId=desc_task_id)

    images = client.api("POST", f"/api/v1/ppt/projects/{binding_id}/generate/images", body={}, timeout=60)
    image_task_id = images.get("taskId")
    require(isinstance(image_task_id, str) and image_task_id, "ppt images did not return taskId")
    image_status = poll_ppt_task(client, binding_id, image_task_id, args.task_timeout)
    require(str(image_status.get("status")).upper() in {"SUCCESS", "COMPLETED"}, f"ppt images failed: {image_status}")
    state.pass_check("ppt image generation", bindingId=binding_id, taskId=image_task_id)

    for export_type in ["pptx", "pdf"]:
        export = client.api(
            "GET",
            f"/api/v1/ppt/projects/{binding_id}/export/{export_type}",
            query={"filename": f"cutover-smoke.{export_type}"},
            timeout=120,
        )
        download_url = export.get("downloadUrl") if isinstance(export, dict) else None
        require(isinstance(download_url, str) and download_url, f"ppt {export_type} export did not return downloadUrl")
        state.pass_check(f"ppt {export_type} export", bindingId=binding_id, downloadUrl=download_url)
        verify_ppt_download(client, state, label=export_type, binding_id=binding_id, download_url=download_url)

    if getattr(args, "ppt_editable_allow_partial", False):
        client.api(
            "PUT",
            f"/api/v1/ppt/projects/{binding_id}",
            body={"export_allow_partial": True},
            timeout=60,
        )
        state.pass_check("ppt editable partial export enabled", bindingId=binding_id)

    editable = client.api("POST", f"/api/v1/ppt/projects/{binding_id}/export/editable-pptx", body={}, timeout=60)
    editable_task_id = editable.get("taskId")
    require(isinstance(editable_task_id, str) and editable_task_id, "editable PPTX export did not return taskId")
    editable_status = poll_ppt_task(client, binding_id, editable_task_id, args.task_timeout)
    require(str(editable_status.get("status")).upper() in {"SUCCESS", "COMPLETED"}, f"editable PPTX failed: {editable_status}")
    state.pass_check("ppt editable export", bindingId=binding_id, taskId=editable_task_id)
    editable_download_url = extract_ppt_task_download_url(editable_status)
    require(editable_download_url, f"editable PPTX task {editable_task_id} did not return a download URL")
    verify_ppt_download(
        client,
        state,
        label="editable-pptx",
        binding_id=binding_id,
        download_url=editable_download_url,
    )


def cleanup(client: Client, state: SmokeState) -> None:
    for post_id in reversed(state.created_posts):
        try:
            client.api("DELETE", f"/api/v1/community/posts/{post_id}")
        except Exception as exc:  # noqa: BLE001 - cleanup must be best effort.
            print(f"[cleanup] failed to unpublish post {post_id}: {exc}", file=sys.stderr)
    for task_id in reversed(state.created_tasks):
        try:
            client.api("DELETE", f"/api/v1/tasks/{task_id}")
        except Exception as exc:  # noqa: BLE001
            print(f"[cleanup] failed to delete task {task_id}: {exc}", file=sys.stderr)
    for binding_id in reversed(state.created_ppt_bindings):
        try:
            client.api("DELETE", f"/api/v1/ppt/projects/{binding_id}")
        except Exception as exc:  # noqa: BLE001
            print(f"[cleanup] failed to delete ppt binding {binding_id}: {exc}", file=sys.stderr)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Smoke checks for qianduan user-web migration cutover.")
    parser.add_argument(
        "--base-url",
        default="http://127.0.0.1",
        help="Frontend/Nginx base URL. --require-all-gates requires an HTTPS non-local target.",
    )
    parser.add_argument("--account", default="user1", help="User account for authenticated checks.")
    parser.add_argument("--password", default="123456", help="User password for authenticated checks.")
    parser.add_argument("--image-tool-code", help="Real production/staging image tool code to test.")
    parser.add_argument("--image-params-json", help="JSON params for the real image tool.")
    parser.add_argument("--video-tool-code", help="Real production/staging video tool code to test.")
    parser.add_argument("--video-params-json", help="JSON params for the real video tool.")
    parser.add_argument("--task-timeout", type=int, default=300, help="Task polling timeout in seconds.")
    parser.add_argument("--publish-media", action="store_true", help="Publish created image/video tasks to community and verify detail.")
    parser.add_argument(
        "--allow-mock-tools",
        action="store_true",
        help="Allow local mock media tools. Use only for local rehearsal, never for production cutover approval.",
    )
    parser.add_argument(
        "--require-all-gates",
        action="store_true",
        help="Fail before network checks unless image, video, media publish, and full PPT gates are all enabled.",
    )
    parser.add_argument("--run-ppt-full", action="store_true", help="Run real PPT generation and export gates.")
    parser.add_argument(
        "--ppt-editable-allow-partial",
        action="store_true",
        help="Allow degraded editable PPTX output for local rehearsal when VLM caption config is not available.",
    )
    parser.add_argument("--ppt-tool-code", default="banana_ppt_generator")
    parser.add_argument("--ppt-creation-type", default="idea")
    parser.add_argument("--ppt-title", default="Cutover PPT smoke")
    parser.add_argument("--ppt-idea-prompt", default="Create a three page migration cutover checklist deck.")
    parser.add_argument(
        "--ppt-template-style",
        default="Clean modern product dashboard style, dark text on light cards, blue accent color, generous spacing.",
        help="Template style description used when no template image is uploaded.",
    )
    parser.add_argument("--ppt-aspect-ratio", default="16:9")
    parser.add_argument("--no-cleanup", action="store_true", help="Keep created community posts and PPT projects.")
    return parser


def build_summary(ok: bool, state: SmokeState, args: argparse.Namespace, error: str | None = None) -> dict[str, Any]:
    approval_mode = "strict" if getattr(args, "require_all_gates", False) else "baseline"
    pending_production_gates = [item["name"] for item in state.skipped]
    if not (getattr(args, "image_tool_code", None) and getattr(args, "image_params_json", None)):
        pending_production_gates.append("real image provider task")
    if not (getattr(args, "video_tool_code", None) and getattr(args, "video_params_json", None)):
        pending_production_gates.append("real video provider task")
    if not getattr(args, "publish_media", False):
        pending_production_gates.append("media publish verification")
    if not getattr(args, "run_ppt_full", False):
        pending_production_gates.append("real PPT generation/export")
    canonical_gate_order = [
        "real image provider task",
        "real video provider task",
        "media publish verification",
        "real PPT generation/export",
    ]
    pending_names = list(dict.fromkeys(pending_production_gates))
    pending_set = set(pending_names)
    pending_production_gates = [name for name in canonical_gate_order if name in pending_set]
    pending_production_gates.extend(name for name in pending_names if name not in canonical_gate_order)
    summary: dict[str, Any] = {
        "ok": ok,
        "approvalReady": ok and approval_mode == "strict" and not pending_production_gates,
        "approvalMode": approval_mode,
        "pendingProductionGates": pending_production_gates,
        **state.__dict__,
    }
    if error is not None:
        summary["error"] = error
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    state = SmokeState()
    client = Client(args.base_url)
    exit_code = 0

    try:
        validate_required_cutover_gates(args)
        image_params = load_json_arg("--image-params-json", args.image_params_json)
        video_params = load_json_arg("--video-params-json", args.video_params_json)
        check_public_routes(client, state)
        check_base_api(client, state)
        check_public_internal_api_blocked(client, state)
        login(client, args.account, args.password, state)

        if args.image_tool_code:
            require(image_params is not None, "--image-tool-code requires --image-params-json")
            create_and_verify_task(
                client,
                state,
                label="image",
                tool_code=args.image_tool_code,
                params=image_params,
                timeout_seconds=args.task_timeout,
                publish=args.publish_media,
                allow_mock_tools=args.allow_mock_tools,
            )
        else:
            state.skip_check("real image provider task", "pass --image-tool-code and --image-params-json")

        if args.video_tool_code:
            require(video_params is not None, "--video-tool-code requires --video-params-json")
            create_and_verify_task(
                client,
                state,
                label="video",
                tool_code=args.video_tool_code,
                params=video_params,
                timeout_seconds=args.task_timeout,
                publish=args.publish_media,
                allow_mock_tools=args.allow_mock_tools,
            )
        else:
            state.skip_check("real video provider task", "pass --video-tool-code and --video-params-json")

        if args.run_ppt_full:
            check_ppt_full(client, state, args)
        else:
            state.skip_check("real PPT generation/export", "pass --run-ppt-full after banana-slides provider settings exist")
    except Exception as exc:  # noqa: BLE001 - report structured failure.
        print(json.dumps(build_summary(False, state, args, error=str(exc)), ensure_ascii=False, indent=2))
        exit_code = 1
    finally:
        if client.token and not args.no_cleanup:
            cleanup(client, state)
        if exit_code == 0:
            print(json.dumps(build_summary(True, state, args), ensure_ascii=False, indent=2))
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
