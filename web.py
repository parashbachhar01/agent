"""A simple web chat page, reachable only from this computer."""
import json
import threading
import uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from agent import ask
from guardrails import Guard
from storage import ROOT

PORT = 8000
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}
# Stricter settings for the test buttons.
TESTS = {
    "steps": {"max_steps": 1},
    "tools": {"allowed": ["calculate"]},
    "cost": {"cost_cap": 0.0001},
    "approval": {},
}

chat_lock = threading.Lock()  # one chat at a time
pending = None  # the action waiting for a yes or no


def ask_browser(name, arguments):
    """Wait for the Approve or Reject button. No answer means no."""
    global pending
    item = {"id": uuid.uuid4().hex, "name": name, "arguments": arguments,
            "done": threading.Event(), "allow": False}
    pending = item
    item["done"].wait(timeout=120)
    pending = None
    return item["allow"]


def chat(message, test=None):
    with chat_lock:
        guard = Guard(approve=ask_browser, **TESTS.get(test, {}))
        # Tests ignore old chat, so the model has to use its tools again.
        answer = ask(message, guard=guard, remember=test is None)
        return {"answer": answer, "events": guard.events}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("content-type", content_type + "; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, value):
        self.send(200, "application/json", json.dumps(value).encode())

    def do_GET(self):
        if self.headers.get("host") not in HOSTS:
            return self.send(404, "text/plain", b"Not found")
        if self.path == "/":
            return self.send(200, "text/html", (ROOT / "index.html").read_bytes())
        if self.path == "/pending":
            item = pending
            return self.send_json(item and {k: item[k] for k in ("id", "name", "arguments")})
        self.send(404, "text/plain", b"Not found")

    def do_POST(self):
        # Host and content type checks stop other websites from using the agent.
        if (
            self.headers.get("host") not in HOSTS
            or self.headers.get("content-type") != "application/json"
            or self.path not in ("/chat", "/approve")
        ):
            return self.send(403, "text/plain", b"Forbidden")
        try:
            size = int(self.headers.get("content-length", 0))
            data = json.loads(self.rfile.read(size))
            if self.path == "/approve":
                item = pending
                if item and item["id"] == data["id"]:
                    item["allow"] = data["allow"] is True
                    item["done"].set()
                return self.send_json({})
            result = chat(str(data["message"]), data.get("test"))
        except Exception as error:
            result = {"answer": f"Error: {error}"}
        self.send_json(result)


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT} (Ctrl+C to stop)")
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
