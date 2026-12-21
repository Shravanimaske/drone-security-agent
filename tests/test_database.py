from src.database import load_events, search


def test_truck_logged_correctly():
    rows = search(load_events("data/sample_events.json"), "truck")
    assert [(r[1], r[2]) for r in rows] == [("12:00", "garage")]


def test_query_by_time():
    db = load_events("data/sample_events.json")
    assert len(search(db, start="00:00", end="00:10")) == 2
