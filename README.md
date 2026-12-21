# Drone Security Analyst Agent

Setup (PowerShell, inside this folder):

    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements-local.txt
    python -m pytest
    streamlit run app.py

Describe one frame (Ollama must be running):

    python src\describe.py data\frames\frame.jpg
