"""OperatorAI simulator server — zero dependencies, runs anywhere.

    python -m app.server          # then open http://localhost:8000

This is the 1-click demo: a WhatsApp-style chat where the agent team takes
real orders against the real database. WhatsApp Business API plugs into the
same SalesAgent.handle() in Week 3.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from . import db
from .agents.sales import SalesAgent

STATIC = Path(__file__).parent.parent / "static"
conn = db.init_db()
sales = SalesAgent(conn)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def _send(self, body, ctype="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            self._send((STATIC / "index.html").read_bytes(), "text/html")
        elif self.path == "/api/menu":
            self._send(db.get_menu(conn))
        elif self.path == "/api/orders":
            rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 20")
            self._send([dict(r) for r in rows])
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        if self.path != "/api/chat":
            self.send_response(404); self.end_headers(); return
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        result = sales.handle(payload.get("customer", "Guest"),
                              payload.get("message", ""))
        self._send(result)


if __name__ == "__main__":
    print("OperatorAI simulator: http://localhost:8000")
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
