"""Payments Agent — sends a payment link, confirms payment, updates the order.

The link generator is pluggable: demo mode makes a local link; production
plugs in Stripe / JazzCash / EasyPaisa by replacing make_link().
"""
import hashlib


class PaymentsAgent:
    name = "Payments Agent"

    def __init__(self, conn, base_url="http://localhost:8000"):
        self.conn = conn
        self.base_url = base_url.rstrip("/")

    def make_link(self, order):
        token = hashlib.sha256(
            f"order-{order['id']}-{order['total']}".encode()).hexdigest()[:12]
        return f"{self.base_url}/pay/{order['id']}?t={token}"

    def request_payment(self, order):
        link = self.make_link(order)
        self.conn.execute("UPDATE orders SET status='awaiting_payment' WHERE id=?",
                          (order["id"],))
        self.conn.commit()
        return {"agent": self.name, "payment_link": link,
                "reply": f"Please pay Rs {order['total']} here: {link}\n"
                         f"Your order is confirmed as soon as payment lands."}

    def confirm_payment(self, order_id):
        self.conn.execute("UPDATE orders SET status='paid' WHERE id=?", (order_id,))
        self.conn.commit()
        row = self.conn.execute("SELECT * FROM orders WHERE id=?",
                                (order_id,)).fetchone()
        return {"agent": self.name, "order": dict(row) if row else None,
                "reply": f"Payment received for order #{order_id}. "
                         f"The kitchen is on it — thank you!"}
