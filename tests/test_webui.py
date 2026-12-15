import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from mlx_engine.webui import WebUI


class FakeModelServer:
    def __init__(self):
        self.requests = []
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_):
                pass

            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length))
                owner.requests.append({
                    "path": self.path,
                    "headers": dict(self.headers),
                    "payload": payload,
                })
                if "fail" in payload["messages"][-1]["content"]:
                    body = b'{"error":{"message":"invalid lengths"}}'
                    self.send_response(400)
                    self.send_header("Content-Type", "application/json")
                else:
                    body = (
                        b'data: {"choices":[{"delta":{"content":"Hello"}}]}\n\n'
                        b'data: {"choices":[],"usage":{"prompt_tokens":4,'
                        b'"completion_tokens":1,"total_tokens":5},'
                        b'"engine_stats":{"decode_tok_s":42.5}}\n\n'
                        b'data: [DONE]\n\n'
                    )
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)
                self.close_connection = True

        self.server = HTTPServer(("127.0.0.1", 0), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    @property
    def port(self):
        return self.server.server_address[1]

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)


class WebUITests(unittest.TestCase):
    def setUp(self):
        self.model = FakeModelServer()
        self.ui = WebUI(
            "127.0.0.1",
            self.model.port,
            "prismmlx/test-model",
            api_key="local-secret",
            port=0,
            max_model_len=2048,
        ).start()

    def tearDown(self):
        self.ui.close()
        self.model.close()

    def request(self, path, *, payload=None, headers=None):
        body = None if payload is None else json.dumps(payload).encode()
        request = Request(
            f"{self.ui.url}{path}",
            data=body,
            headers={"Content-Type": "application/json", **(headers or {})},
        )
        try:
            with urlopen(request, timeout=10) as response:
                return response.status, dict(response.headers), response.read()
        except HTTPError as error:
            return error.code, dict(error.headers), error.read()

    def test_serves_bundled_chat_interface_and_model_config(self):
        status, headers, body = self.request("/")
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers["Content-Type"])
        self.assertIn("Message PrismMLX", body.decode())
        self.assertIn("Thinking", body.decode())
        self.assertNotIn("microphone", body.decode().lower())
        self.assertIn("frame-ancestors 'none'", headers["Content-Security-Policy"])

        status, _, body = self.request("/api/config")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["model"], "prismmlx/test-model")
        self.assertEqual(json.loads(body)["thinking_default"], False)

        status, headers, _ = self.request("/assets/app.js")
        self.assertEqual(status, 200)
        self.assertIn("text/javascript", headers["Content-Type"])
        self.assertIn("decode_tok_s", self.request("/assets/app.js")[2].decode())

    def test_proxy_forces_served_model_and_forwards_thinking_and_stream(self):
        status, headers, body = self.request(
            "/api/chat",
            payload={
                "messages": [{"role": "user", "content": "Hi"}],
                "thinking": True,
                "model": "some-other-model",
            },
            headers={"X-PrismMLX-UI": "1"},
        )
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "text/event-stream")
        self.assertIn(b'"decode_tok_s":42.5', body)
        upstream = self.model.requests[-1]
        self.assertEqual(upstream["path"], "/v1/chat/completions")
        self.assertEqual(upstream["headers"]["Authorization"], "Bearer local-secret")
        self.assertEqual(upstream["payload"]["model"], "prismmlx/test-model")
        self.assertTrue(upstream["payload"]["chat_template_kwargs"]["enable_thinking"])
        self.assertEqual(upstream["payload"]["temperature"], 0)
        self.assertNotIn("repetition_penalty", upstream["payload"])
        self.assertTrue(upstream["payload"]["stream"])
        self.assertNotIn("max_tokens", upstream["payload"])

    def test_proxy_rejects_cross_origin_and_missing_ui_header(self):
        payload = {"messages": [{"role": "user", "content": "Hi"}], "thinking": False}
        status, _, _ = self.request(
            "/api/chat",
            payload=payload,
            headers={"X-PrismMLX-UI": "1", "Origin": "https://example.com"},
        )
        self.assertEqual(status, 403)
        status, _, _ = self.request("/api/chat", payload=payload)
        self.assertEqual(status, 403)
        self.assertEqual(self.model.requests, [])

    def test_proxy_rejects_foreign_host_header(self):
        status, _, _ = self.request(
            "/api/chat",
            payload={"messages": [{"role": "user", "content": "Hi"}]},
            headers={"X-PrismMLX-UI": "1", "Host": "example.com"},
        )
        self.assertEqual(status, 403)
        self.assertEqual(self.model.requests, [])

    def test_proxy_returns_json_for_upstream_errors(self):
        status, headers, body = self.request(
            "/api/chat",
            payload={
                "messages": [{"role": "user", "content": "please fail"}],
                "thinking": False,
            },
            headers={"X-PrismMLX-UI": "1"},
        )
        self.assertEqual(status, 400)
        self.assertIn("application/json", headers["Content-Type"])
        self.assertEqual(json.loads(body)["error"]["message"], "model server returned HTTP 400")


if __name__ == "__main__":
    unittest.main()
