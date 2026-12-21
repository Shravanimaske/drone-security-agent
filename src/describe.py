import sys
from pathlib import Path

from ollama import chat
from pydantic import BaseModel


class Vehicle(BaseModel):
    type: str
    colour: str
    position: str


class Frame(BaseModel):
    scene: str
    vehicles: list[Vehicle]
    people_count: int
    activity: str
    hazards: list[str]


PROMPT = """Describe only what is clearly visible in this image.
Do not guess text on clothing or vehicles. Use "unknown" if unsure.
List each vehicle once, count the people, and note any hazards."""


def describe(image_path):
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image not found: {path}")
    response = chat(
        model="qwen3-vl:2b",
        messages=[{"role": "user", "content": PROMPT, "images": [str(path)]}],
        format=Frame.model_json_schema(),
        think=False,
        options={"temperature": 0},
    )
    return Frame.model_validate_json(response.message.content)


if __name__ == "__main__":
    print(describe(sys.argv[1]).model_dump_json(indent=2))
