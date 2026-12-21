import json
import sqlite3


def load_events(json_path, db_path=":memory:"):
    """Create the frame index and fill it from a JSON file."""
    db = sqlite3.connect(db_path)
    db.execute("""CREATE TABLE IF NOT EXISTS frames (
        frame_id INTEGER PRIMARY KEY, time TEXT, zone TEXT,
        description TEXT, objects TEXT)""")
    with open(json_path, encoding="utf-8") as file:
        for e in json.load(file):
            db.execute(
                "INSERT OR REPLACE INTO frames VALUES (?, ?, ?, ?, ?)",
                (e["frame_id"], e["time"], e["zone"], e["description"],
                 ",".join(e["objects"])),
            )
    db.commit()
    return db


def search(db, obj="", start="00:00", end="23:59"):
    """Find frames by object and time range."""
    return db.execute(
        "SELECT frame_id, time, zone, description FROM frames "
        "WHERE objects LIKE ? AND time BETWEEN ? AND ? ORDER BY frame_id",
        (f"%{obj}%", start, end),
    ).fetchall()
