import streamlit as st

import pipeline

REPLIES = {
    "SAFETY_TEAM": "We're so sorry. A member of our safety team is looking at this right now and will contact you in minutes.",
    "ESCALATE": "Thank you. A senior member of our support team will get back to you today.",
    "NEEDS_TRIAGE": "Thanks for your message. A member of our team will read it and get back to you.",
    "AUTO_REFUND": "Sorry about that! We've refunded ${refund:.2f} to your card.",
    "REFUND_REVIEW": "Sorry about that. Our team will review a refund and get back to you shortly.",
    "RETENTION": "We're really sorry. Someone from our team will reach out to you personally.",
    "CLOSE_THANKS": "Thank you so much, we've passed this on to the team!",
    "TEAM_QUEUE": "Thanks, our {team} team has your message and will reply soon.",
}

st.title("Forkline help")

customer_id = st.text_input("Customer id")
order_id = st.text_input("Order id")
text = st.text_area("What went wrong?")

if st.button("Send", type="primary"):
    if not text.strip():
        st.warning("Please tell us what went wrong.")
    else:
        with st.spinner("Sending..."):
            ticket, decision = pipeline.raise_ticket(customer_id.strip(), order_id.strip(), text)
        st.success(f"Ticket {ticket['id']}: " + REPLIES[decision["action"]].format(**decision))
