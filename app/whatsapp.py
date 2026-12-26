"""WhatsApp Business API adapter (Meta Cloud API).

Set WHATSAPP_TOKEN and WHATSAPP_PHONE_ID in .env, point Meta's webhook at
POST /webhook/whatsapp, and the same agent team answers real customers.
Without credentials the simulator is the demo — this module stays dormant.
"""
import json
import os
import urllib.request

from .operator import Operator


def parse_incoming(payload):
    """Extract (customer_number, message_text) from a Meta webhook payload."""
    try:
        value = payload["entry"][0]["changes"][0]["value"]
        msg = value["messages"][0]
        return msg["from"], msg["text"]["body"]
    except (KeyError, IndexError, TypeError):
        return None, None


def send_whatsapp(to, text):
    token = os.environ.get("WHATSAPP_TOKEN")
    phone_id = os.environ.get("WHATSAPP_PHONE_ID")
    if not token or not phone_id:
        return {"sent": False, "reason": "WHATSAPP_TOKEN / WHATSAPP_PHONE_ID not set"}
    req = urllib.request.Request(
        f"https://graph.facebook.com/v21.0/{phone_id}/messages",
        data=json.dumps({
            "messaging_product": "whatsapp", "to": to,
            "type": "text", "text": {"body": text},
        }).encode(),
        headers={"Authorization": f"Bearer {token}",
                 "Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        return {"sent": True, "status": resp.status}


def handle_webhook(conn, payload):
    customer, text = parse_incoming(payload)
    if not customer:
        return {"ignored": True}
    result = Operator(conn).handle(customer, text)
    send_whatsapp(customer, result["reply"])
    return result
