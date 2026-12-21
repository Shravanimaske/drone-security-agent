"""Gemini reads frames and answers questions. Alerts stay rule based."""
import json
from typing import Literal

from google import genai
from google.genai import errors
from pydantic import BaseModel, Field

# Tried in order. The second is used if the first is busy or rate limited.
MODELS = ["gemini-3.8-flash", "gemini-3.5-flash-lite"]


def generate(client, **request):
    for model in MODELS:
        try:
            return client.models.generate_content(model=model, **request)
        except errors.APIError as error:
            if error.code not in (429, 503) or model == MODELS[-1]:
                raise


class Event(BaseModel):
    time: str = Field(pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    zone: Literal["main gate", "garage", "driveway", "backyard"]
    altitude_m: float | None
    objects: list[Literal["person", "truck", "car", "motorcycle", "fire",
                          "smoke", "accident", "person_down"]]
    vehicle: str


def read_frame(api_key, frame_text, telemetry_text, client=None):
    client = client or genai.Client(api_key=api_key)
    prompt = (
        "Extract one event. Use only what the input states. Use 24-hour HH:MM. "
        "vehicle is colour and model if given, else an empty string. "
        f"Frame: {frame_text}\nTelemetry: {telemetry_text}")
    reply = generate(
        client, contents=prompt,
        config={"response_mime_type": "application/json",
                "response_schema": Event})
    event = Event.model_validate_json(reply.text).model_dump()
    event["description"] = frame_text
    return event


def ask(api_key, question, context, client=None):
    client = client or genai.Client(api_key=api_key)
    prompt = (
        "You are a property security analyst. Answer only from the data and "
        "cite frame numbers. Say so if the data does not show something.\n"
        f"Data: {json.dumps(context)}\nQuestion: {question}")
    return generate(client, contents=prompt).text
