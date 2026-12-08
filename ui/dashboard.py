import json

import pandas as pd
import streamlit as st

import db

NEEDS_A_PERSON = ["SAFETY_TEAM", "ESCALATE", "NEEDS_TRIAGE", "REFUND_REVIEW", "RETENTION"]
DONE_BY_CODE = ["AUTO_REFUND", "CLOSE_THANKS"]
COLUMNS = ["time", "ticket", "action", "team", "mood", "impact", "flags", "why", ""]
WIDTHS = [1, 1, 2, 2.5, 1.5, 1.5, 2, 3, 1.3]

st.set_page_config(layout="wide")
st.title("Support dashboard")


@st.fragment(run_every=2)
def live_queue():
    tickets = sorted(db.get_tickets(), key=lambda t: t["priority"], reverse=True)

    open_tickets = [t for t in tickets if t["status"] == "open" and t["action"] not in DONE_BY_CODE]
    a, b, c = st.columns(3)
    a.metric("Open tickets", len(open_tickets))
    b.metric("Handled by code", sum(t["action"] in DONE_BY_CODE for t in tickets))
    c.metric("Waiting for a person", sum(t["action"] in NEEDS_A_PERSON for t in open_tickets))

    for col, name in zip(st.columns(WIDTHS), COLUMNS):
        col.caption(name)
    for t in open_tickets:
        answers = json.loads(t["answers"]) if t["answers"] else {}
        flags = [name for name in ["safety", "wants_refund", "will_leave"] if answers.get(name, {}).get("noul", 0) >= 0.5]
        mood = answers.get("mood", {}).get("score", 0)
        impact = answers.get("impact", {}).get("score", 0)

        cols = st.columns(WIDTHS, vertical_alignment="center")
        cols[0].write(t["created_at"][11:16])
        cols[1].write(t["id"])
        cols[2].write(t["action"])
        cols[3].write(t["team"])
        cols[4].progress(mood / 3, text=f"{mood:.1f}")
        cols[5].progress(impact / 3, text=f"{impact:.1f}")
        cols[6].write(", ".join(flags))
        cols[7].write(t["reason"])
        if cols[8].button("Open", key=t["id"]):
            st.session_state.open = t["id"]
            st.rerun()


@st.dialog("Ticket details", width="large")
def show_ticket(ticket_id):
    ticket = next(t for t in db.get_tickets() if t["id"] == ticket_id)
    st.write(ticket["text"])
    st.caption(f"{ticket['id']} · {ticket['action']} → {ticket['team']} · {ticket['reason']} · status: {ticket['status']}")

    if ticket["answers"]:
        answers = json.loads(ticket["answers"])
        left, right = st.columns(2)
        with left:
            topic = answers["topic"]
            st.markdown(f"**topic**: {topic['choice']} (confidence {topic['confidence']:.2f})")
            st.bar_chart(pd.Series(topic["probabilities"]), horizontal=True, height=260)
        with right:
            for name in ["topic_fits", "safety", "legal_threat", "wants_refund", "will_leave"]:
                st.progress(answers[name]["noul"], text=f"{name}: {answers[name]['noul']:.2f}")
            for name in ["mood", "impact"]:
                st.progress(answers[name]["score"] / 3, text=f"{name}: {answers[name]['score']:.2f} of 3")

    if ticket["action"] in NEEDS_A_PERSON and ticket["status"] == "open":
        if ticket["action"] == "REFUND_REVIEW":
            amount = st.number_input("Refund", value=float(ticket["refund"] or 0), step=0.5)
            if st.button("Approve refund", type="primary"):
                db.add_refund(ticket["order_id"], ticket["created_at"][:10], amount)
                db.resolve_ticket(ticket["id"])
                st.rerun()
        if st.button("Mark resolved"):
            db.resolve_ticket(ticket["id"])
            st.rerun()


live_queue()

if "open" in st.session_state:
    show_ticket(st.session_state.pop("open"))
