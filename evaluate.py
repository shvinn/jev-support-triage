import json

import db

with open("data/tickets.json") as f:
    expected = {t["id"]: t["expected"] for t in json.load(f)}

rows = db.get_tickets()
matches = 0
for row in rows:
    ok = row["action"] == expected[row["id"]]
    matches += ok
    mark = "ok  " if ok else "MISS"
    print(f"{mark} {row['id']}  expected {expected[row['id']]:13} got {row['action']:13} {row['reason']}")

print(f"\n{matches} of {len(rows)} match")
