Drone Security Analyst Agent

An AI analyst for a property watched by a docked drone. It describes video frames, saves them in a searchable index, raises security alerts from clear rules, remembers which zones were checked recently, and answers questions about what it saw.

Live app: https://drone-security-agent-36blenbcje2rocdxsulffa.streamlit.app/

This was a take-home project. There is no real drone connected: telemetry is simulated and video is uploaded, not streamed.

What it does
Frame reading. Gemini turns a typed frame, or sampled frames from an uploaded video, into structured events: time, zone, objects, vehicle and description.
Frame index. Every event is stored in SQLite and can be searched by object or time range.
Alerts. Plain, tested rules raise alerts. They are not decided by the model.
Property memory. Tracks when each zone was last observed, marks stale zones, and recommends where to check next.
Questions. Answers only from stored frames, cites frame numbers, and says when the data does not show something.
Alert rules
Alert	Condition
Person at main gate	Two sightings 5 to 30 minutes apart, between 22:00 and 05:00
Repeat vehicle	The same vehicle description seen twice
Hazard	Fire, smoke, accident or person down

A zone becomes stale after 2 hours at night or 6 hours by day. These are starting values, not tuned on real data. Change them in src/rules.py and src/memory.py.

How it works
Text frame or video clip + simulated telemetry
        -> Gemini extracts objects and descriptions
        -> frame index (SQLite)
        -> alert rules + property memory
        -> Streamlit dashboard and questions

If the main Gemini model is busy or rate limited, the app tries a lighter backup model.

Project structure
app.py              Streamlit dashboard
src/ai.py           Gemini frame reading, questions, model fallback
src/video.py        Samples video frames and describes them
src/database.py     SQLite frame index and search
src/rules.py        Alert rules
src/memory.py       Property memory
src/describe.py     Optional local Qwen3-VL experiment (Ollama)
tests/              pytest tests
data/               Sample events
Run it locally

You need Python 3.10 or later and a free Gemini API key from Google AI Studio.

python -m venv .venv
.venv\Scripts\Activate.ps1        # Windows PowerShell
pip install -r requirements-local.txt
python -m pytest
streamlit run app.py

Create .streamlit/secrets.toml and add your key. This file is ignored by Git.

GEMINI_API_KEY = "your-key-here"

Without a key, the app still runs. Alerts, search and property memory work, and the AI features show a message.

Deploy
Push the repository to GitHub.
Create an app on Streamlit Community Cloud with app.py as the main file.
Add GEMINI_API_KEY under the app's Secrets settings.

The deployed app only needs requirements.txt. The local model experiment needs requirements-local.txt.

Limitations
Events have no dates, so property memory assumes frames arrive in time order within 24 hours.
Frames you add are kept only for the browser session.
Video analysis samples up to six frames, so short events can be missed.
Time and zone are entered by hand, and uploaded clips have no altitude.
Vehicles are matched by their text description, not by identity.
The free Gemini quota is shared by everyone using the live app.
Next steps
Read real drone telemetry for time, position and altitude.
Store events with dates in a persistent database, and use a queue for incoming frames.
Label a set of frames and measure missed and invented objects.
Send alerts to the owner's phone.
Local model experiment

I first tried Qwen3-VL 2B with Ollama on a laptop with 8 GB RAM. It gave empty replies, runaway output and slow runs, so the deployed app uses the Gemini API. src/describe.py keeps that experiment.

Video credit

Add the source and licence of the sample drone clip here if you publish it. Do not commit video files you do not have the right to share.
