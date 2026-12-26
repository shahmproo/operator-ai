"""Day-1 tests: parsing, totals, stock, handoff. Run: python -m pytest tests/ -q
(or plain: python tests/test_sales.py)"""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from app import db
from app.agents.sales import SalesAgent, parse_order


def fresh():
    tmp = tempfile.mktemp(suffix=".db")
    return db.init_db(tmp)


def test_parse_quantities():
    conn = fresh()
    items = parse_order(conn, "2 chicken burgers and a cold drink")
    assert [(i["name"], q) for i, q in items] == [("Chicken Burger", 2), ("Cold Drink", 1)]


def test_number_words():
    conn = fresh()
    items = parse_order(conn, "do shawarma and teen cold drink")
    assert [(i["name"], q) for i, q in items] == [("Chicken Shawarma", 2), ("Cold Drink", 3)]


def test_total_comes_from_db():
    conn = fresh()
    out = SalesAgent(conn).handle("Ali", "2 chicken burgers and a cold drink")
    assert out["order"]["total"] == 2 * 450 + 120


def test_stock_decrements_and_blocks():
    conn = fresh()
    agent = SalesAgent(conn)
    agent.handle("Ali", "15 club sandwich")
    out = agent.handle("Ali", "1 club sandwich")
    assert "only have 0" in out["reply"]


def test_unknown_hands_off_to_human():
    conn = fresh()
    out = SalesAgent(conn).handle("Ali", "do you sell pizza?")
    assert out.get("handoff") is True


def test_menu():
    conn = fresh()
    out = SalesAgent(conn).handle("Ali", "menu")
    assert "Chicken Burger" in out["reply"]


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("test_"):
            fn(); print("PASS", name)
    print("All Day-1 tests passed.")
