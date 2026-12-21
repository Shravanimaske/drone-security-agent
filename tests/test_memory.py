from src.memory import next_zone, zone_status


def test_never_seen_zone_is_recommended():
    events = [{"zone": "garage", "time": "12:00"}]
    status = zone_status(events, ["garage", "backyard"], "12:30")
    assert next_zone(status) == "backyard"


def test_stale_sooner_at_night():
    day = zone_status([{"zone": "garage", "time": "10:00"}], ["garage"], "13:00")
    night = zone_status([{"zone": "garage", "time": "23:00"}], ["garage"], "02:00")
    assert not day[0]["stale"]
    assert night[0]["stale"]


def test_nothing_to_recommend_when_fresh():
    status = zone_status([{"zone": "garage", "time": "23:50"}], ["garage"], "00:10")
    assert next_zone(status) is None