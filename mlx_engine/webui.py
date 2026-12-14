"""Bundled loopback web interface for a running PrismMLX model server."""
from __future__ import annotations

from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from typing import Callable


WEB_PORT = 9134
MAX_REQUEST_BYTES = 2 * 1024 * 1024
MAX_NEW_TOKENS = 1024
_WEB_ROOT = Path(__file__).with_name("web")
_FILES = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/assets/app.css": ("app.css", "text/css; charset=utf-8"),
    "/assets/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
_SECURITY_HEADERS = {
    "Cache-Control": "no-store",
    "Content-Security-Policy": (
        "default-src 'self'; img-src 'self' data:; style-src 'self'; "
        "script-src 'self'; connect-src 'self'; base-uri 'none'; "
        "frame-ancestors 'none'; form-action 'self'"
    ),
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
}


def _upstream_address(host: str) -> str:
    if host in {"", "0.0.0.0"}:
        return "127.0.0.1"
    if host == "::":
        return "::1"
    return host


def _validate_messages(messages) -> list[dict[str, str]]:
    if not isinstance(messages, list) or not 1 <= len(messages) <= 200:
        raise ValueError("messages must be a non-empty list")
    clean = []
    total = 0
    for message in messages:
        if not isinstance(message, dict):
            raise ValueError("each message must be an object")
        role = message.get("role")
        content = message.get("content")
        if role not in {"system", "user", "assistant"} or not isinstance(content, str):
            raise ValueError("unsupported chat message")
        total += len(content)
        if total > 1_000_000:
            raise ValueError("conversation is too large")
        clean.append({"role": role, "content": content})
    if not any(message["role"] == "user" for message in clean):
        raise ValueError("conversation needs a user message")
    return clean


class WebUI:
    """Threaded static server and same-origin proxy for one model server."""

    def __init__(
        self,
        model_host: str,
        model_port: int,
        model_name: str,
        *,
        api_key: str | None = None,
        host: str = "127.0.0.1",
        port: int = WEB_PORT,
        max_model_len: int | None = None,
        log: Callable[[str], None] | None = None,
    ):
        self.upstream_host = _upstream_address(model_host)
        self.upstream_port = int(model_port)
        self.model_name = model_name
        self.api_key = api_key
        self.host = host
        self.port = int(port)
        self.max_new_tokens = min(MAX_NEW_TOKENS, max_model_len or MAX_NEW_TOKENS)
        self.log = log or (lambda message: None)
        self.server: ThreadingHTTPServer | None = None
        self.thread: threading.Thread | None = None

    @property
    def url(self) -> str:
        host = "127.0.0.1" if self.host in {"", "0.0.0.0"} else self.host
        if ":" in host and not host.startswith("["):
            host = f"[{host}]"
        return f"http://{host}:{self.port}"

    def accepts_host(self, host_header: str) -> bool:
        host_name = self.host.strip("[]")
        if host_name in {"", "0.0.0.0"}:
            host_name = "127.0.0.1"
        names = {"127.0.0.1", "localhost", "::1", host_name}
        allowed = set()
        for name in names:
            formatted = f"[{name}]" if ":" in name else name
            allowed.add(f"{formatted}:{self.port}")
            if self.port == 80:
                allowed.add(formatted)
        return host_header.lower() in {value.lower() for value in allowed}

    def start(self) -> "WebUI":
        ui = self

        class Handler(_WebHandler):
            web_ui = ui

        try:
            server = ThreadingHTTPServer((self.host, self.port), Handler)
        except OSError as error:
            raise OSError(
                error.errno,
                f"could not start the PrismMLX web interface on {self.host}:{self.port}: "
                f"{error.strerror}",
            ) from error
        self.server = server
        self.port = int(server.server_address[1])
        self.thread = threading.Thread(
            target=server.serve_forever,
            name="prismmlx-webui",
            daemon=True,
        )
        self.thread.start()
        return self

    def close(self) -> None:
        if self.server is not None:
            self.server.shutdown()
            self.server.server_close()
            self.server = None
        if self.thread is not None:
            self.thread.join(timeout=5)
            self.thread = None


class _WebHandler(BaseHTTPRequestHandler):
    server_version = "PrismMLX-Web"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    def log_message(self, message, *args):
        self.web_ui.log(
            f"Web UI: {self.client_address[0]} {message % args}",
        )

    def _headers(self, content_type: str, length: int | None = None):
        self.send_header("Content-Type", content_type)
        if length is not None:
            self.send_header("Content-Length", str(length))
        for name, value in _SECURITY_HEADERS.items():
            self.send_header(name, value)

    def _json(self, status: int, payload: dict):
        body = json.dumps(payload).encode()
        self.send_response(status)
        self._headers("application/json; charset=utf-8", len(body))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def _error(self, status: int, message: str):
        self._json(status, {"error": {"message": message}})

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/config":
            self._json(200, {
                "model": self.web_ui.model_name,
                "thinking_default": False,
                "max_new_tokens": self.web_ui.max_new_tokens,
            })
            return
        if path == "/favicon.ico":
            self.send_response(204)
            self._headers("image/x-icon", 0)
            self.end_headers()
            return
        asset = _FILES.get(path)
        if asset is None:
            self._error(404, "not found")
            return
        name, content_type = asset
        try:
            body = (_WEB_ROOT / name).read_bytes()
        except OSError:
            self._error(500, "web interface asset is missing")
            return
        self.send_response(200)
        self._headers(content_type, len(body))
        self.end_headers()
        try:
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        if self.path != "/api/chat":
            self._error(404, "not found")
            return
        if self.headers.get("X-PrismMLX-UI") != "1":
            self._error(403, "missing web interface request header")
            return
        host = self.headers.get("Host", "")
        if not self.web_ui.accepts_host(host):
            self._error(403, "invalid Host header")
            return
        origin = self.headers.get("Origin")
        if origin and origin not in {f"http://{host}", f"https://{host}"}:
            self._error(403, "cross-origin requests are not allowed")
            return
        if self.headers.get_content_type() != "application/json":
            self._error(415, "Content-Type must be application/json")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 1 <= length <= MAX_REQUEST_BYTES:
            self._error(413, "request is empty or too large")
            return
        try:
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError("request must be an object")
            messages = _validate_messages(data.get("messages"))
            thinking = data.get("thinking", False)
            if not isinstance(thinking, bool):
                raise ValueError("thinking must be true or false")
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as error:
            self._error(400, str(error))
            return
        payload = {
            "model": self.web_ui.model_name,
            "messages": messages,
            "temperature": 0,
            "repetition_penalty": 1,
            "stream": True,
            "stream_options": {"include_usage": True},
            "chat_template_kwargs": {"enable_thinking": thinking},
        }
        self._proxy(payload)

    def do_OPTIONS(self):
        self._error(405, "cross-origin requests are not allowed")

    def _proxy(self, payload: dict):
        ui = self.web_ui
        headers = {"Content-Type": "application/json"}
        if ui.api_key:
            headers["Authorization"] = f"Bearer {ui.api_key}"
        connection = HTTPConnection(ui.upstream_host, ui.upstream_port)
        response_started = False
        try:
            connection.request(
                "POST",
                "/v1/chat/completions",
                body=json.dumps(payload).encode(),
                headers=headers,
            )
            response = connection.getresponse()
            if response.status != 200:
                response.read(MAX_REQUEST_BYTES)
                self._error(response.status, f"model server returned HTTP {response.status}")
                return
            self.send_response(200)
            self.send_header(
                "Content-Type",
                response.getheader("Content-Type", "text/event-stream"),
            )
            self.send_header("Connection", "close")
            self.send_header("X-Accel-Buffering", "no")
            for name, value in _SECURITY_HEADERS.items():
                self.send_header(name, value)
            self.end_headers()
            response_started = True
            self.close_connection = True
            try:
                while chunk := response.read1(8192):
                    self.wfile.write(chunk)
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                pass
        except (OSError, TimeoutError, HTTPException) as error:
            ui.log(f"Web UI: model proxy failed: {error}")
            if not response_started:
                try:
                    self._error(502, "could not reach the model server")
                except (BrokenPipeError, ConnectionResetError):
                    pass
        finally:
            connection.close()


def start_web_ui(model_host: str, model_port: int, model_name: str, **kwargs) -> WebUI:
    """Create and start a web interface. Keyword arguments match WebUI."""
    return WebUI(model_host, model_port, model_name, **kwargs).start()
