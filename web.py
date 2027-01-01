"""A simple web chat page, reachable only from this computer."""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

from agent import ask
from storage import ROOT

PORT = 8000
HOSTS = {f"localhost:{PORT}", f"127.0.0.1:{PORT}"}


class Handler(BaseHTTPRequestHandler):
    def send(self, status, content_type, body):
        self.send_response(status)
        self.send_header("content-type", content_type + "; charset=utf-8")
        self.send_header("content-length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.headers.get("host") not in HOSTS or self.path != "/":
            return self.send(404, "text/plain", b"Not found")
        self.send(200, "text/html", (ROOT / "index.html").read_bytes())

    def do_POST(self):
        # Host and content type checks stop other websites from using the agent.
        if (
            self.headers.get("host") not in HOSTS
            or self.headers.get("content-type") != "application/json"
            or self.path != "/chat"
        ):
            return self.send(403, "text/plain", b"Forbidden")
        try:
            size = int(self.headers.get("content-length", 0))
            message = json.loads(self.rfile.read(size))["message"]
            answer = ask(str(message))
        except Exception as error:
            answer = f"Error: {error}"
        self.send(200, "application/json", json.dumps({"answer": answer}).encode())


if __name__ == "__main__":
    print(f"Open http://localhost:{PORT} (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
