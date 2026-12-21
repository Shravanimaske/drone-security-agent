from pathlib import Path

import streamlit as st

from src.database import load_events, search

st.set_page_config(page_title="Drone Security Analyst", layout="wide")
st.title("Drone Security Analyst")

db = load_events(Path(__file__).parent / "data" / "sample_events.json")
choice = st.selectbox("Show events for", ["all", "truck", "person"])
rows = search(db, "" if choice == "all" else choice)
st.dataframe(
    [dict(zip(["Frame", "Time", "Zone", "Description"], r)) for r in rows],
    hide_index=True,
)
