import json
import os
import tempfile
from pathlib import Path

import streamlit as st

from src.ai import ask, read_frame
from src.database import load_events, search
from src.memory import next_zone, zone_status
from src.rules import check_alerts
from src.video import describe_frames, sample_frames, to_events

ZONES = ["main gate", "garage", "driveway", "backyard"]
OBJECTS = ["person", "truck", "car", "motorcycle", "fire", "smoke",
           "accident", "person_down"]
DATA = Path(__file__).parent / "data" / "sample_events.json"

st.set_page_config(page_title="Drone Security Analyst", layout="wide")
st.title("Drone Security Analyst")

if "added" not in st.session_state:
    st.session_state.added = []

with st.sidebar.form("new_frame", clear_on_submit=True):
    st.subheader("Simulate a frame")
    time = st.time_input("Time", value=None, step=60)
    zone = st.selectbox("Zone", ZONES)
    objects = st.multiselect("Objects", OBJECTS)
    vehicle = st.text_input("Vehicle (optional)", placeholder="blue Ford F150")
    description = st.text_input("Description")
    submitted = st.form_submit_button("Add frame")

sample = json.loads(DATA.read_text(encoding="utf-8"))

if submitted:
    if time is None or not objects:
        st.sidebar.error("Choose a time and at least one object.")
    else:
        st.session_state.added.append({
            "frame_id": len(sample) + len(st.session_state.added) + 1,
            "time": time.strftime("%H:%M"),
            "zone": zone,
            "objects": objects,
            "vehicle": vehicle.strip(),
            "description": description or f"{', '.join(objects)} at {zone}",
        })

if st.sidebar.button("Reset added frames"):
    st.session_state.pop("clip", None)
    st.session_state.added = []

events = sample + st.session_state.added
db = load_events(DATA)
for e in st.session_state.added:
    db.execute("INSERT INTO frames VALUES (?, ?, ?, ?, ?)",
               (e["frame_id"], e["time"], e["zone"], e["description"],
                ",".join(e["objects"])))

st.subheader("Alerts")
alerts = list(dict.fromkeys(check_alerts(events)))
for alert in alerts:
    st.warning(alert)
if not alerts:
    st.info("No alerts.")

st.subheader("Frame index")
left, middle, right = st.columns(3)
choice = left.selectbox("Object", ["all"] + OBJECTS)
start = middle.time_input("From", value=None, step=60)
end = right.time_input("To", value=None, step=60)
rows = search(
    db,
    "" if choice == "all" else choice,
    start.strftime("%H:%M") if start else "00:00",
    end.strftime("%H:%M") if end else "23:59",
)
st.dataframe(
    [dict(zip(["Frame", "Time", "Zone", "Description"], r)) for r in rows],
    hide_index=True,
)

seen = sorted({o for e in events for o in e["objects"]})
st.caption(f"Objects seen so far: {', '.join(seen)}")

st.subheader("Property memory")
status = zone_status(events, ZONES, events[-1]["time"])
st.caption(f"As of the latest frame, {events[-1]['time']}")
st.dataframe(status, hide_index=True)
target = next_zone(status)
if target:
    st.info(f"Recommended next check: {target}")

st.subheader("AI analyst")
try:
    key = st.secrets["GEMINI_API_KEY"]
except (KeyError, FileNotFoundError):
    key = None

if not key:
    st.info("Add GEMINI_API_KEY to the app secrets to enable the AI analyst.")
else:
    frame_text = st.text_input("Frame", placeholder="Blue truck at gate")
    telemetry = st.text_input(
        "Telemetry", placeholder="Time 00:01, location: gate, altitude 20 m")
    if st.button("Read frame") and frame_text and telemetry:
        try:
            event = read_frame(key, frame_text, telemetry)
            event["frame_id"] = len(events) + 1
            st.session_state.added.append(event)
            st.rerun()
        except Exception as error:
            st.error(f"Could not read the frame: {error}")

    question = st.text_input("Ask a question", value="Summarise the video in one sentence.")
    if st.button("Ask"):
        try:
            context = {"frames": events, "alerts": alerts, "zones": status}
            st.write(ask(key, question, context))
        except Exception as error:
            st.error(f"The AI request failed: {error}")

st.subheader("Analyse a video")
st.caption("Use footage you may share. Sampled frames are sent to Google.")
clip = st.file_uploader("Video clip", type=["mp4", "mov", "avi"])
left, middle = st.columns(2)
clip_zone = left.selectbox("Zone filmed", ZONES)
clip_start = middle.time_input("Clip start time", value=None, step=60)
if st.button("Analyse video", disabled=not (key and clip and clip_start)):
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp:
            temp.write(clip.getvalue())
        frames = sample_frames(temp.name)
        os.remove(temp.name)
        if not frames:
            raise ValueError("No frames could be read from this file.")
        found = to_events(describe_frames(key, frames), frames,
                          clip_start.strftime("%H:%M"), clip_zone,
                          len(events) + 1)
        st.session_state.added.extend(found)
        st.session_state.clip = [(jpg, e) for (_, jpg), e in zip(frames, found)]
        st.rerun()
    except Exception as error:
        st.error(f"Could not analyse the video: {error}")

for jpg, e in st.session_state.get("clip", []):
    picture, text = st.columns([1, 2])
    picture.image(jpg)
    text.write(f"**Frame {e['frame_id']}, {e['time']}:** {e['description']}")
