"""Property memory: when was each zone last observed?"""
from src.rules import is_night, minutes

STALE_NIGHT, STALE_DAY = 120, 360  # minutes; change and justify


def zone_status(events, zones, now):
    """Events are in arrival order, covering less than 24 hours."""
    limit = STALE_NIGHT if is_night(now) else STALE_DAY
    last = {e["zone"]: e["time"] for e in events}
    status = []
    for zone in zones:
        if zone not in last:
            status.append({"zone": zone, "last_seen": "never",
                           "minutes_ago": None, "stale": True})
            continue
        age = (minutes(now) - minutes(last[zone])) % 1440
        status.append({"zone": zone, "last_seen": last[zone],
                       "minutes_ago": age, "stale": age > limit})
    return status


def next_zone(status):
    """Recommend a never-seen zone first, then the oldest stale one."""
    stale = [s for s in status if s["stale"]]
    if not stale:
        return None
    return max(stale, key=lambda s: 1440 if s["minutes_ago"] is None
               else s["minutes_ago"])["zone"]