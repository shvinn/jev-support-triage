from typesafe_sdk import Choice, Noul, Score, TypeSafeClient

client = TypeSafeClient(model="jev-1.14.0", timeout=60)

questions = {
    "topic": Choice(
        instructions="What is the main problem the customer is writing about?",
        criteria={
            "food_quality": "The food arrived but was cold, spilled, crushed, undercooked or tasted off",
            "wrong_or_missing": "An item was missing, or the order had wrong items or someone else's food",
            "delivery": "The order was very late, never arrived, or was marked delivered but not received",
            "driver_conduct": "How the driver behaved: rude, careless, or asked for extra money",
            "billing": "Charges, double charges, promo codes, a failed payment, or the status of a refund",
            "account": "Logging in, passwords, changing email or phone, or deleting the account",
            "app_problem": "The app crashes, freezes, won't load, or a button doesn't work",
            "feedback": "A compliment or a suggestion, with nothing to fix",
        },
    ),
    "topic_fits": Noul(
        instructions="The message is from a customer who orders food on the app, writing about their own order, "
        "payment, account or the app. Not from a restaurant, a driver, or someone asking about a job."
    ),
    "safety": Noul(
        instructions="Someone may be hurt, ill or unsafe: an allergic reaction, food poisoning, a foreign object "
        "in the food, an injury, or being threatened or harassed."
    ),
    "legal_threat": Noul(
        instructions="The customer threatens legal action, a bank chargeback, or a complaint to a regulator."
    ),
    "wants_refund": Noul(instructions="The customer asks for money back, credit, or a replacement order."),
    "will_leave": Noul(
        instructions="The customer says or clearly implies they will stop using the app, delete their account, "
        "or switch to a competitor."
    ),
    "mood": Score(
        instructions="How is the customer feeling?",
        criteria=[
            "Friendly or neutral, just reporting what happened",
            "Disappointed but polite",
            "Annoyed, complaining firmly",
            "Angry: harsh words, all caps, or demands",
        ],
    ),
    "impact": Score(
        instructions="How badly was the meal affected?",
        criteria=[
            "No problem with the meal itself (a question, an account issue, or feedback)",
            "Minor: a small extra was missing or the order was a little late",
            "Part of the meal was unusable or missing",
            "The whole order was unusable or never arrived",
        ],
    ),
}


def item_questions(items):
    return {
        f"item_{i}": Noul(instructions=f'The "{name}" in this order was missing, wrong, spilled, cold or otherwise unusable.')
        for i, name in enumerate(items, 1)
    }


def judge(text, order=None):
    state = {"ticket": text}
    asked = questions
    if order:
        state["order"] = order
        asked = {**questions, **item_questions(order["items"])}
    response = client.system_one(state=state, questions=asked)
    return response.model_dump()


if __name__ == "__main__":
    import json

    order = {
        "restaurant": "Bangkok Street",
        "items": ["Pad Thai", "Spring Rolls"],
        "total": 24.5,
        "status": "delivered",
        "minutes_late": 40,
    }
    ticket = "My pad thai showed up 40 minutes late and the spring rolls were missing. Pretty annoyed, honestly."
    print(json.dumps(judge(ticket, order), indent=2))
