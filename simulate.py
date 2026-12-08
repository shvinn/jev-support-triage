import json
import sys

import db
import pipeline

db.reset()

with open("data/tickets.json") as f:
    tickets = json.load(f)

only = sys.argv[1:]
for ticket in tickets:
    if only and ticket["id"] not in only:
        continue
    decision = pipeline.handle(ticket)
    print(f"{ticket['created_at'][11:16]}  {ticket['id']}  {decision['action']:13} {decision['reason']}")
    answers = db.get_answers(ticket["id"])
    if answers:
        topic = answers["topic"]
        print(f"{'':12}topic {topic['choice']}, confidence {topic['confidence']}, fits {answers['topic_fits']['noul']}")
