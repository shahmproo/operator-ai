"""Manager Agent — the owner's nightly report, written from real numbers."""
from collections import Counter

from .. import db


class ManagerAgent:
    name = "Manager Agent"

    def __init__(self, conn):
        self.conn = conn

    def daily_report(self):
        orders = [dict(r) for r in self.conn.execute(
            "SELECT * FROM orders WHERE date(created_at) = date('now')")]
        paid = [o for o in orders if o["status"] == "paid"]
        revenue = sum(o["total"] for o in paid)
        pending = [o for o in orders if o["status"] != "paid"]

        sold = Counter()
        for o in orders:
            for part in o["items"].split(", "):
                qty, _, name = part.partition(" x ")
                if qty.isdigit():
                    sold[name] += int(qty)
        best = sold.most_common(1)
        low = db.low_stock(self.conn, 10)

        lines = [
            "📊 Tonight's report",
            f"Orders today: {len(orders)} ({len(paid)} paid, {len(pending)} pending)",
            f"Revenue collected: Rs {revenue}",
        ]
        if best:
            lines.append(f"Best seller: {best[0][0]} ({best[0][1]} sold)")
        if low:
            lines.append("Restock soon: " + ", ".join(
                f"{i['name']} ({i['stock']} left)" for i in low))
        else:
            lines.append("Stock looks healthy.")
        return "\n".join(lines)
