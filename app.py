import streamlit as st

import db

db.load_sample_data()

page = st.navigation([
    st.Page("ui/customer.py", title="Raise a ticket", icon="🍔"),
    st.Page("ui/dashboard.py", title="Support dashboard", icon="📋"),
])
page.run()
