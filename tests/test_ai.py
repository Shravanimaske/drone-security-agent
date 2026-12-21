from types import SimpleNamespace

from google.genai import errors

from src.ai import MODELS, ask, read_frame


def test_frame_text_becomes_event():
    reply = ('{"time":"00:01","zone":"main gate","altitude_m":20,'
             '"objects":["truck"],"vehicle":"blue truck"}')
    fake = SimpleNamespace(models=SimpleNamespace(
        generate_content=lambda **_: SimpleNamespace(text=reply)))
    event = read_frame("", "blue truck at gate", "Time 00:01", client=fake)
    assert event["zone"] == "main gate"
    assert event["objects"] == ["truck"]


def test_busy_model_falls_back():
    tried = []

    def call(model, **_):
        tried.append(model)
        if model == MODELS[0]:
            raise errors.APIError(503, {"error": {"message": "busy"}})
        return SimpleNamespace(text="ok")

    fake = SimpleNamespace(models=SimpleNamespace(generate_content=call))
    assert ask("", "Anything?", {}, client=fake) == "ok"
    assert tried == MODELS