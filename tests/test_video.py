import cv2
import numpy as np

from src.rules import check_alerts
from src.video import sample_frames, to_events


def test_frames_are_sampled(tmp_path):
    path = str(tmp_path / "clip.mp4")
    writer = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), 10, (64, 48))
    for _ in range(30):
        writer.write(np.zeros((48, 64, 3), np.uint8))
    writer.release()
    assert len(sample_frames(path)) == 6


def test_vehicle_in_one_clip_is_one_visit():
    seen = [{"description": "d", "objects": ["truck"], "vehicle": "Blue truck"}] * 3
    frames = [(0, b""), (5, b""), (10, b"")]
    assert check_alerts(to_events(seen, frames, "12:00", "garage", 1)) == []
