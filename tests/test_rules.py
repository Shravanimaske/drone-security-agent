from src.rules import check_alerts


def event(time, zone="main gate", objects=("person",), **extra):
    return {"time": time, "zone": zone, "objects": list(objects), **extra}


def test_alert_raised_at_midnight():
    assert check_alerts([event("23:58"), event("00:04")]) == [
        "Person seen at main gate at 23:58 and 00:04."]


def test_no_alert_in_daytime():
    assert check_alerts([event("12:00"), event("12:10")]) == []


def test_single_sighting_is_not_loitering():
    assert check_alerts([event("00:01")]) == []


def test_repeat_vehicle():
    truck = dict(objects=("truck",), vehicle="blue Ford F150")
    assert len(check_alerts([event("09:00", **truck), event("15:00", **truck)])) == 1


def test_hazard():
    assert check_alerts([event("14:00", "garage", ("smoke",))]) == [
        "Hazard: smoke seen at garage, 14:00."]