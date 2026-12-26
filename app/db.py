"""OperatorAI — core data layer: menu, stock, orders (SQLite, zero dependencies)."""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent.parent / "operator.db"

SEED_MENU = [
    # name, price (PKR), stock, aliases (comma separated, lowercase)
    ("Chicken Burger", 450, 40, "burger,chicken burger,zinger"),
    ("Beef Burger", 650, 25, "beef burger,smash burger"),
    ("Chicken Shawarma", 300, 60, "shawarma,wrap"),
    ("Loaded Fries", 350, 35, "fries,loaded fries"),
    ("Cold Drink", 120, 100, "cold drink,drink,coke,sprite,pepsi"),
    ("Mint Margarita", 250, 30, "margarita,mint margarita"),
    ("Chicken Biryani", 400, 20, "biryani,chicken biryani"),
    ("Club Sandwich", 500, 15, "sandwich,club sandwich"),
]


def connect(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=DB_PATH):
    conn = connect(db_path)
    conn.executescript(
        """
        CREATE TABLE IF NOT EXISTS menu (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            price INTEGER NOT NULL,
            stock INTEGER NOT NULL,
            aliases TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            customer TEXT NOT NULL,
            items TEXT NOT NULL,
            total INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            created_at TEXT NOT NULL DEFAULT (datetime('now'))
        );
        """
    )
    if conn.execute("SELECT COUNT(*) FROM menu").fetchone()[0] == 0:
        conn.executemany(
            "INSERT INTO menu (name, price, stock, aliases) VALUES (?, ?, ?, ?)",
            SEED_MENU,
        )
    conn.commit()
    return conn


def get_menu(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM menu ORDER BY id")]


def find_item(conn, text):
    """Match free text to a menu item via name/aliases. Longest alias wins."""
    text = text.lower()
    best = None
    for item in get_menu(conn):
        for alias in [item["name"].lower()] + item["aliases"].split(","):
            if alias in text and (best is None or len(alias) > best[0]):
                best = (len(alias), item)
    return best[1] if best else None


def create_order(conn, customer, items):
    """items: list of (menu_item_dict, qty). Decrements stock, returns order dict."""
    total = sum(i["price"] * q for i, q in items)
    summary = ", ".join(f"{q} x {i['name']}" for i, q in items)
    cur = conn.execute(
        "INSERT INTO orders (customer, items, total) VALUES (?, ?, ?)",
        (customer, summary, total),
    )
    for i, q in items:
        conn.execute("UPDATE menu SET stock = stock - ? WHERE id = ?", (q, i["id"]))
    conn.commit()
    return {"id": cur.lastrowid, "customer": customer, "items": summary,
            "total": total, "status": "pending"}


def low_stock(conn, threshold=10):
    return [dict(r) for r in conn.execute(
        "SELECT * FROM menu WHERE stock <= ? ORDER BY stock", (threshold,))]
