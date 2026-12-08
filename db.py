import json
import sqlite3

conn = sqlite3.connect("forkline.db", check_same_thread=False)
conn.row_factory = sqlite3.Row

conn.executescript("""
create table if not exists customers (id text primary key, name text);
create table if not exists refunds (order_id text, date text, amount real);
create table if not exists orders (
    id text primary key, customer_id text, restaurant text, items text, total real,
    placed_at text, promised_at text, delivered_at text, status text
);
create table if not exists tickets (
    id text primary key, created_at text, customer_id text, order_id text, text text,
    topic text, action text, team text, refund real, priority real, reason text,
    answers text, status text default 'open'
);
""")


def load_sample_data():
    if conn.execute("select count(*) from customers").fetchone()[0]:
        return
    with open("data/orders.json") as f:
        data = json.load(f)
    for c in data["customers"]:
        conn.execute("insert into customers values (?, ?)", (c["id"], c["name"]))
    for o in data["orders"]:
        conn.execute(
            "insert into orders values (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (o["id"], o["customer_id"], o["restaurant"], json.dumps(o["items"]), o["total"],
             o["placed_at"], o["promised_at"], o["delivered_at"], o["status"]),
        )
        for r in o.get("refunds", []):
            conn.execute("insert into refunds values (?, ?, ?)", (o["id"], r["date"], r["amount"]))
    conn.commit()


def reset():
    for table in ["customers", "refunds", "orders", "tickets"]:
        conn.execute(f"delete from {table}")
    conn.commit()
    load_sample_data()


def get_order(order_id):
    return conn.execute("select * from orders where id = ?", (order_id,)).fetchone()


def count_refunds(customer_id, since):
    return conn.execute(
        """select count(*) from refunds
           join orders on orders.id = refunds.order_id
           where orders.customer_id = ? and refunds.date >= ?""",
        (customer_id, since),
    ).fetchone()[0]


def add_refund(order_id, date, amount):
    conn.execute("insert into refunds values (?, ?, ?)", (order_id, date, amount))
    conn.commit()


def save_ticket(ticket, answers, decision):
    conn.execute(
        """insert or replace into tickets
           (id, created_at, customer_id, order_id, text, topic, action, team, refund, priority, reason, answers)
           values (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (ticket["id"], ticket["created_at"], ticket["customer_id"], ticket["order_id"], ticket["text"],
         answers["topic"]["choice"] if answers else None, decision["action"], decision["team"], decision["refund"],
         decision["priority"], decision["reason"], json.dumps(answers)),
    )
    conn.commit()


def resolve_ticket(ticket_id):
    conn.execute("update tickets set status = 'resolved' where id = ?", (ticket_id,))
    conn.commit()


def get_answers(ticket_id):
    row = conn.execute("select answers from tickets where id = ?", (ticket_id,)).fetchone()
    return json.loads(row["answers"])


def get_tickets():
    return [dict(t) for t in conn.execute("select * from tickets order by created_at")]
