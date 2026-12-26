"""Sales Agent — understands an order message, confirms it, never invents prices.

Design rule (learned from Sehat AI): numbers come from the database, never
from the language model. The LLM layer (app/llm.py) only rephrases; parsing
and totals are deterministic and tested.
"""
import re

from .. import db

NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
                "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "ek": 1, "do": 2, "teen": 3, "char": 4, "paanch": 5}


def parse_order(conn, message):
    """Return list of (item, qty) found in the message."""
    text = message.lower()
    found = []
    # split on 'and' / ',' / '+' so each chunk carries its own quantity
    for chunk in re.split(r"\band\b|,|\+", text):
        item = db.find_item(conn, chunk)
        if not item:
            continue
        qty = 1
        m = re.search(r"\b(\d+)\b", chunk)
        if m:
            qty = int(m.group(1))
        else:
            for word, n in NUMBER_WORDS.items():
                if re.search(rf"\b{word}\b", chunk):
                    qty = n
                    break
        found.append((item, qty))
    return found


class SalesAgent:
    name = "Sales Agent"

    def __init__(self, conn):
        self.conn = conn

    def handle(self, customer, message):
        text = message.lower().strip()
        if any(w in text for w in ("menu", "what do you have", "price list")):
            lines = [f"• {i['name']} — Rs {i['price']}" for i in db.get_menu(self.conn)]
            return {"agent": self.name,
                    "reply": "Here's our menu:\n" + "\n".join(lines) +
                             "\nJust tell me what you'd like to order."}
        items = parse_order(self.conn, message)
        if not items:
            return {"agent": self.name, "handoff": True,
                    "reply": "I couldn't match that to our menu, so I'm handing "
                             "you to a human. Type 'menu' to see what we serve."}
        for item, qty in items:
            if item["stock"] < qty:
                return {"agent": self.name,
                        "reply": f"Sorry, we only have {item['stock']} x "
                                 f"{item['name']} left. Want fewer, or something else?"}
        order = db.create_order(self.conn, customer, items)
        return {"agent": self.name, "order": order,
                "reply": f"Order #{order['id']} confirmed: {order['items']}.\n"
                         f"Total: Rs {order['total']}. "
                         f"Our Payments Agent will send your payment link next."}
