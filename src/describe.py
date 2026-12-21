import sys
from pathlib import Path
from pydantic import BaseModel, Field
from ollama import chat
from pydantic import BaseModel


class Vehicle(BaseModel):
    type: str
    colour: str
    position: str

class Frame(BaseModel):
    scene: str
    people_count: int
    activity: str
    hazards: list[str] = Field(max_length=5)
    vehicles: list[Vehicle] = Field(max_length=8)


PROMPT = """Describe only what is clearly visible in this image.
Do not guess text on clothing or vehicles. Use "unknown" if unsure.
List each vehicle once, count the people, and note any hazards."""


def describe(image_path):
    path = Path(image_path)
    if not path.is_file():
        raise FileNotFoundError(f"Image not found: {path}")
    response = chat(
        model="qwen3-vl:2b-instruct",
        messages=[{"role": "user", "content": PROMPT, "images": [str(path)]}],
        format=Frame.model_json_schema(),
        think=False,
        options={"temperature": 0, "num_ctx": 8192,
                 "num_predict": 1500, "repeat_penalty": 1.15},
    )
    raw = response.message.content or response.message.thinking or ""
    start, end = raw.find("{"), raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON ({response.done_reason}): {raw[:300]!r}")
    return Frame.model_validate_json(raw[start:end + 1])

if __name__ == "__main__":
    print(describe(sys.argv[1]).model_dump_json(indent=2))
