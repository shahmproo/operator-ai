"""OperatorAI simulator + owner dashboard — zero dependencies.

    python -m app.server
    Chat demo:  http://localhost:8000
    Dashboard:  http://localhost:8000/dashboard
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlparse

from . import db
from .agents.manager import ManagerAgent
from .agents.payments import PaymentsAgent
from .operator import Operator
from .whatsapp import handle_webhook

STATIC = Path(__file__).parent.parent / "static"
conn = db.init_db()
operator = Operator(conn)
payments = PaymentsAgent(conn)
manager = ManagerAgent(conn)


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
        path = urlparse(self.path).path
        if path in ("/", "/index.html"):
            self._send((STATIC / "index.html").read_bytes(), "text/html")
        elif path == "/dashboard":
            self._send((STATIC / "dashboard.html").read_bytes(), "text/html")
        elif path == "/api/menu":
            self._send(db.get_menu(conn))
        elif path == "/api/orders":
            rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 50")
            self._send([dict(r) for r in rows])
        elif path == "/api/report":
            self._send({"report": manager.daily_report()})
        elif path.startswith("/pay/"):
            order_id = int(path.split("/")[2])
            result = payments.confirm_payment(order_id)
            self._send(f"<h2>✅ {result['reply']}</h2>".encode(), "text/html")
        else:
            self.send_response(404); self.end_headers()

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length) or b"{}")
        if self.path == "/api/chat":
            self._send(operator.handle(payload.get("customer", "Guest"),
                                       payload.get("message", "")))
        elif self.path == "/webhook/whatsapp":
            self._send(handle_webhook(conn, payload))
        else:
            self.send_response(404); self.end_headers()


if __name__ == "__main__":
    print("OperatorAI chat:      http://localhost:8000")
    print("OperatorAI dashboard: http://localhost:8000/dashboard")
    HTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
