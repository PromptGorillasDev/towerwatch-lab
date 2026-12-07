"""Read the event logs that every tower sends.

One line per event, comma separated:

    2026-12-03T07:15:00Z,TW-014,camera,offline,
    2026-12-03T07:20:00Z,TW-014,battery,level,63

Times are UTC. The last field is a number for battery readings and empty otherwise.
"""

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parent.parent / "data" / "logs"


@dataclass(frozen=True)
class Event:
    time: datetime  # timezone-aware, UTC
    tower: str
    component: str  # camera, battery, motion, door, note
    state: str  # online/offline, level, detected, open/closed, free text
    value: float | None = None


def parse_line(line: str) -> Event:
    ts, tower, component, state, value = line.strip().split(",", 4)
    time = datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return Event(time, tower, component, state, float(value) if value else None)


def read_log(path: Path) -> list[Event]:
    events = []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.strip() and not line.startswith("#"):
            events.append(parse_line(line))
    return events


def read_all(log_dir: Path = LOG_DIR) -> list[Event]:
    events = []
    for path in sorted(Path(log_dir).glob("*.log")):
        events.extend(read_log(path))
    return sorted(events, key=lambda e: e.time)


def latest_battery(events: list[Event]) -> dict[str, float]:
    """Most recent battery percentage per tower."""
    latest: dict[str, Event] = {}
    for e in events:
        if e.component == "battery" and e.value is not None:
            if e.tower not in latest or e.time >= latest[e.tower].time:
                latest[e.tower] = e
    return {tower: e.value for tower, e in latest.items()}


def camera_state(events: list[Event]) -> dict[str, str]:
    """Last known camera state per tower: 'online' or 'offline'."""
    state: dict[str, str] = {}
    for e in sorted(events, key=lambda e: e.time):
        if e.component == "camera":
            state[e.tower] = e.state
    return state
