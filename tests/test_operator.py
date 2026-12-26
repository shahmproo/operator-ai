"""Full-team tests: order → payment → report, stock alerts, WhatsApp parsing.
Run: python tests/test_operator.py"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from app import db
from app.agents.payments import PaymentsAgent
from app.operator import Operator
from app.whatsapp import parse_incoming


def fresh():
    return db.init_db(tempfile.mktemp(suffix=".db"))


def test_full_flow_order_to_paid():
    conn = fresh()
    op = Operator(conn)
    out = op.handle("Ali", "2 chicken burgers and a cold drink")
    assert out["order"]["total"] == 1020
    assert out["payment_link"].endswith(f"/pay/{out['order']['id']}?t=" +
                                        out["payment_link"].split("t=")[1])
    paid = PaymentsAgent(conn).confirm_payment(out["order"]["id"])
    assert paid["order"]["status"] == "paid"


def test_manager_report_numbers():
    conn = fresh()
    op = Operator(conn)
    out = op.handle("Ali", "2 chicken burgers")
    PaymentsAgent(conn).confirm_payment(out["order"]["id"])
    report = op.handle("Owner", "report")["reply"]
    assert "Orders today: 1 (1 paid" in report
    assert "Revenue collected: Rs 900" in report
    assert "Best seller: Chicken Burger (2 sold)" in report


def test_low_stock_alert_to_owner():
    conn = fresh()
    op = Operator(conn)
    out = op.handle("Ali", "10 club sandwich")  # stock 15 -> 5
    assert any("Club Sandwich" in a for a in out["owner_alerts"])


def test_stock_command():
    conn = fresh()
    out = Operator(conn).handle("Owner", "stock")
    assert "Chicken Burger: 40" in out["reply"]


def test_whatsapp_payload_parsing():
    payload = {"entry": [{"changes": [{"value": {"messages": [
        {"from": "923001234567", "text": {"body": "2 burgers"}}]}}]}]}
    assert parse_incoming(payload) == ("923001234567", "2 burgers")
    assert parse_incoming({}) == (None, None)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("All operator tests passed.")
