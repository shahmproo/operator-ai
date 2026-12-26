"""Orchestrator — routes a customer message through the agent team.

Sales takes the order → Inventory checks stock → Payments sends the link.
Owner commands ('report', 'stock') go to the Manager/Inventory agents.
The WhatsApp webhook (app/whatsapp.py) and the simulator both call this.
"""
from .agents.inventory import InventoryAgent
from .agents.manager import ManagerAgent
from .agents.payments import PaymentsAgent
from .agents.sales import SalesAgent


class Operator:
    def __init__(self, conn):
        self.conn = conn
        self.sales = SalesAgent(conn)
        self.inventory = InventoryAgent(conn)
        self.payments = PaymentsAgent(conn)
        self.manager = ManagerAgent(conn)

    def handle(self, customer, message):
        text = message.lower().strip()
        if text in ("report", "daily report", "sales report"):
            return {"agent": self.manager.name,
                    "reply": self.manager.daily_report()}
        if text in ("stock", "inventory"):
            return {"agent": self.inventory.name,
                    "reply": self.inventory.stock_report()}

        result = self.sales.handle(customer, message)
        if "order" not in result:
            return result

        order = result["order"]
        alerts = self.inventory.check_after_order(order)
        payment = self.payments.request_payment(order)
        reply = result["reply"] + "\n\n" + payment["reply"]
        return {"agent": "Sales + Payments Agents", "order": order,
                "payment_link": payment["payment_link"],
                "owner_alerts": alerts, "reply": reply}
