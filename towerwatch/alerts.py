"""Alert rules for the tower fleet.

Three rules:
  * camera_offline  - a camera is offline for more than 15 minutes
  * battery_low     - a battery reading below 20 percent
  * night_intrusion - motion detected between 22:00 and 06:00 local time
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from .events import Event

# The fleet runs in the Netherlands. December is winter time: UTC+1.
LOCAL_TZ = timezone(timedelta(hours=1), "CET")

BATTERY_LOW_PERCENT = 20
CAMERA_OFFLINE_MINUTES = 15
NIGHT_START_HOUR = 22
NIGHT_END_HOUR = 6


@dataclass(frozen=True)
class Alert:
    time: datetime
    tower: str
    rule: str
    detail: str


def is_night(time: datetime) -> bool:
    hour = time.hour
    return hour >= NIGHT_START_HOUR or hour < NIGHT_END_HOUR


def battery_alerts(events: list[Event]) -> list[Alert]:
    """One alert each time a battery drops below the threshold."""
    alerts = []
    was_low: dict[str, bool] = {}
    for e in sorted(events, key=lambda e: e.time):
        if e.component != "battery" or e.value is None:
            continue
        low = e.value < BATTERY_LOW_PERCENT
        if low and not was_low.get(e.tower, False):
            alerts.append(Alert(e.time, e.tower, "battery_low", f"battery at {e.value:.0f}%"))
        was_low[e.tower] = low
    return alerts


def intrusion_alerts(events: list[Event]) -> list[Alert]:
    return [
        Alert(e.time, e.tower, "night_intrusion", "motion detected at night")
        for e in events
        if e.component == "motion" and e.state == "detected" and is_night(e.time)
    ]


def camera_alerts(events: list[Event]) -> list[Alert]:
    alerts = []
    offline_since: dict[str, datetime] = {}
    for e in sorted(events, key=lambda e: e.time):
        if e.component != "camera":
            continue
        if e.state == "offline":
            offline_since.setdefault(e.tower, e.time)
        elif e.state == "online" and e.tower in offline_since:
            start = offline_since.pop(e.tower)
            minutes = (e.time - start).total_seconds() / 60
            if minutes > CAMERA_OFFLINE_MINUTES:
                alerts.append(Alert(start, e.tower, "camera_offline", f"camera offline {minutes:.0f} min"))
    return alerts


def all_alerts(events: list[Event]) -> list[Alert]:
    alerts = battery_alerts(events) + intrusion_alerts(events) + camera_alerts(events)
    return sorted(alerts, key=lambda a: (a.time, a.tower, a.rule))
