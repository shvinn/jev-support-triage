import json
import uuid
from datetime import datetime, timedelta

import db
import rules
import triage


def minutes_late(order):
    if not order["delivered_at"]:
        return None
    late = datetime.fromisoformat(order["delivered_at"]) - datetime.fromisoformat(order["promised_at"])
    return max(0, int(late.total_seconds() // 60))


def order_facts(order):
    return {
        "restaurant": order["restaurant"],
        "items": [item["name"] for item in json.loads(order["items"])],
        "total": order["total"],
        "status": order["status"],
        "minutes_late": minutes_late(order),
    }


def handle(ticket):
    order = db.get_order(ticket["order_id"]) if ticket["order_id"] else None
    created = datetime.fromisoformat(ticket["created_at"])

    try:
        response = triage.judge(ticket["text"], order_facts(order) if order else None)
    except Exception as error:
        decision = {"action": "NEEDS_TRIAGE", "team": "triage", "refund": 0.0, "priority": 1,
                    "reason": f"Jev failed: {error}"}
        db.save_ticket(ticket, None, decision)
        return decision

    answers = response["answers"]
    since = (created - timedelta(days=30)).date().isoformat()
    refunds = db.count_refunds(ticket["customer_id"], since) if ticket["customer_id"] else 0
    decision = rules.decide(answers, order, refunds)
    db.save_ticket(ticket, answers, decision)
    if decision["action"] == "AUTO_REFUND":
        db.add_refund(ticket["order_id"], ticket["created_at"][:10], decision["refund"])

    return decision


def raise_ticket(customer_id, order_id, text):
    ticket = {
        "id": "T-" + uuid.uuid4().hex[:6].upper(),
        "created_at": datetime.now().isoformat(timespec="seconds"),
        "customer_id": customer_id or None,
        "order_id": order_id or None,
        "text": text,
    }
    return ticket, handle(ticket)
