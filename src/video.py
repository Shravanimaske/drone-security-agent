"""Sample frames from a clip and have Gemini describe them in one request."""
from typing import Literal

import cv2
from google import genai
from google.genai import types
from pydantic import BaseModel, TypeAdapter

from src.ai import generate


class Seen(BaseModel):
    description: str
    objects: list[Literal["person", "truck", "car", "motorcycle", "fire",
                          "smoke", "accident", "person_down"]]
    vehicle: str


def sample_frames(path, count=6):
    """Return evenly spaced frames as (seconds, jpeg bytes)."""
    video = cv2.VideoCapture(str(path))
    total = int(video.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = video.get(cv2.CAP_PROP_FPS) or 30
    frames = []
    for i in range(min(count, max(total, 0))):
        position = i * total // min(count, total)
        video.set(cv2.CAP_PROP_POS_FRAMES, position)
        ok, image = video.read()
        if not ok:
            continue
        scale = min(1.0, 960 / image.shape[1])
        image = cv2.resize(image, None, fx=scale, fy=scale)
        frames.append((position / fps, cv2.imencode(".jpg", image)[1].tobytes()))
    video.release()
    return frames


def describe_frames(api_key, frames, client=None):
    client = client or genai.Client(api_key=api_key)
    parts = [types.Part.from_bytes(data=jpg, mime_type="image/jpeg")
             for _, jpg in frames]
    prompt = (
        f"These are {len(frames)} frames from one clip, in order. Return one "
        "entry per frame. Describe only what is clearly visible. vehicle is "
        "the colour and type of the main vehicle, worded the same way each "
        "time it is the same one, else an empty string.")
    reply = generate(client, contents=parts + [prompt], config={
        "response_mime_type": "application/json",
        "response_schema": list[Seen]})
    seen = TypeAdapter(list[Seen]).validate_json(reply.text)
    if len(seen) != len(frames):
        raise ValueError(f"Expected {len(frames)} frames, got {len(seen)}")
    return [s.model_dump() for s in seen]


def to_events(seen, frames, start, zone, first_id):
    """Add simulated telemetry. A vehicle counts once per clip."""
    hours, mins = map(int, start.split(":"))
    events, counted = [], set()
    for i, (item, (seconds, _)) in enumerate(zip(seen, frames)):
        total = (hours * 60 + mins + int(seconds // 60)) % 1440
        vehicle = item["vehicle"].strip().lower()
        events.append({**item, "frame_id": first_id + i, "zone": zone,
                       "time": f"{total // 60:02d}:{total % 60:02d}",
                       "vehicle": "" if vehicle in counted else vehicle})
        counted.add(vehicle)
    return events
