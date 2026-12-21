"""Alert rules. Change these values to ones you can justify."""

NIGHT_START, NIGHT_END = "22:00", "05:00"
MIN_GAP_MINUTES, MAX_GAP_MINUTES = 5, 30
REPEAT_VISITS = 2
HAZARDS = {"fire", "smoke", "accident", "person_down"}


def minutes(time):
    hours, mins = time.split(":")
    return int(hours) * 60 + int(mins)


def is_night(time):
    return time >= NIGHT_START or time <= NIGHT_END


def check_alerts(events):
    """Take events in the order they arrive and return alert messages."""
    alerts = []
    person_times = []  # night sightings at the main gate
    vehicle_times = {}  # vehicle name -> sighting times
    for e in events:
        time, zone, objects = e["time"], e["zone"], set(e["objects"])

        for hazard in sorted(objects & HAZARDS):
            alerts.append(f"Hazard: {hazard} seen at {zone}, {time}.")

        if "person" in objects and zone == "main gate" and is_night(time):
            for earlier in person_times:
                # % 1440 handles sightings either side of midnight
                gap = (minutes(time) - minutes(earlier)) % 1440
                if MIN_GAP_MINUTES <= gap <= MAX_GAP_MINUTES:
                    alerts.append(
                        f"Person seen at main gate at {earlier} and {time}.")
                    break
            person_times.append(time)

        # "vehicle" is optional, for example "blue Ford F150"
        if e.get("vehicle"):
            seen = vehicle_times.setdefault(e["vehicle"], [])
            seen.append(time)
            if len(seen) == REPEAT_VISITS:
                alerts.append(
                    f"{e['vehicle']} seen {len(seen)} times: {', '.join(seen)}.")
    return alerts