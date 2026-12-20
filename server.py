"""Serve only the local control panel. Requests run one experiment at a time."""
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import secrets
import webbrowser

from database import Database
from service import handle


ROOT = Path(__file__).parent
TOKEN = secrets.token_urlsafe(32)


class Panel(BaseHTTPRequestHandler):
    def send_data(self, content, mime, status=200):
        raw = content.encode()
        self.send_response(status)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        if self.path != "/":
            return self.send_error(404)
        page = (ROOT / "panel.html").read_text(encoding="utf8")
        self.send_data(page.replace("SESSION_TOKEN", TOKEN), "text/html")

    def do_POST(self):
        if self.path != "/run" or self.headers.get("X-Lab") != TOKEN:
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", 0))
            if not 0 < size <= 2048:
                raise ValueError("Invalid request size")
            request = json.loads(self.rfile.read(size))
            result = handle(self.server.store, request)
            self.send_data(json.dumps(result), "application/json")
        except Exception as error:
            self.send_data(json.dumps({"error": str(error)}), "application/json", 400)


def serve(open_page=True):
    with HTTPServer(("127.0.0.1", 0), Panel) as server:
        server.store = Database(ROOT / "data")
        address = f"http://127.0.0.1:{server.server_port}/"
        print(address, flush=True)
        if open_page:
            webbrowser.open(address)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
