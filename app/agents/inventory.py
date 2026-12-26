"""Inventory Agent — watches stock after every order, warns the owner early."""
from .. import db


class InventoryAgent:
    name = "Inventory Agent"

    def __init__(self, conn, low_threshold=10):
        self.conn = conn
        self.low_threshold = low_threshold

    def check_after_order(self, order):
        """Return owner alerts for anything running low after this order."""
        alerts = []
        for item in db.low_stock(self.conn, self.low_threshold):
            if item["name"] in order["items"]:
                alerts.append(
                    f"⚠️ {item['name']} is down to {item['stock']} — "
                    f"consider restocking today.")
        return alerts

    def stock_report(self):
        lines = [f"• {i['name']}: {i['stock']}" for i in db.get_menu(self.conn)]
        return "Current stock:\n" + "\n".join(lines)
