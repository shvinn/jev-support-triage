import json

POLICY = {
    "safety": 0.4,
    "legal_threat": 0.6,
    "topic_fits": 0.3,
    "topic_confidence": 0.67,
    "wants_refund": 0.7,
    "item_problem": 0.5,
    "will_leave": 0.7,
    "auto_refund_limit": 15.00,
    "refunds_per_month": 2,
}

REFUND_TOPICS = ["food_quality", "wrong_or_missing", "delivery"]


def decide(answers, order, refunds_last_30_days):
    topic = answers["topic"]
    mood = answers["mood"]["score"]
    impact = answers["impact"]["score"]
    priority = mood + impact

    def result(action, team, reason, refund=0.0, bonus=0):
        return {"action": action, "team": team, "refund": refund, "priority": priority + bonus, "reason": reason}

    if answers["safety"]["noul"] >= POLICY["safety"]:
        return result("SAFETY_TEAM", "safety", "someone may be hurt or unsafe", bonus=10)

    if answers["legal_threat"]["noul"] >= POLICY["legal_threat"]:
        return result("ESCALATE", "senior support", "legal or chargeback threat", bonus=5)

    if answers["topic_fits"]["noul"] < POLICY["topic_fits"]:
        return result("NEEDS_TRIAGE", "triage", "doesn't fit any of our topics", bonus=1)

    if topic["confidence"] < POLICY["topic_confidence"]:
        return result("NEEDS_TRIAGE", "triage", f"not sure about the topic ({topic['confidence']:.2f})", bonus=1)

    if answers["wants_refund"]["noul"] >= POLICY["wants_refund"]:
        items = json.loads(order["items"]) if order else []
        amount = 0.0
        for i, item in enumerate(items, 1):
            if answers[f"item_{i}"]["noul"] >= POLICY["item_problem"]:
                amount += item["price"]
        amount = round(amount, 2)
        if topic["choice"] not in REFUND_TOPICS:
            return result("REFUND_REVIEW", topic["choice"], f"refund asked, but topic is {topic['choice']}", amount)
        if amount == 0:
            return result("REFUND_REVIEW", topic["choice"], "refund asked, but no item had a problem")
        if amount > POLICY["auto_refund_limit"]:
            return result("REFUND_REVIEW", topic["choice"], f"${amount:.2f} is over the auto-refund limit", amount)
        if refunds_last_30_days >= POLICY["refunds_per_month"]:
            return result("REFUND_REVIEW", topic["choice"], f"{refunds_last_30_days} refunds in the last 30 days", amount)
        return result("AUTO_REFUND", topic["choice"], f"refunded ${amount:.2f}", amount)

    if answers["will_leave"]["noul"] >= POLICY["will_leave"] and mood >= 2:
        return result("RETENTION", "retention", "upset and about to leave", bonus=3)

    if topic["choice"] == "feedback":
        return result("CLOSE_THANKS", "feedback", "thanked and closed", bonus=-5)

    return result("TEAM_QUEUE", topic["choice"], f"sent to {topic['choice']}")
