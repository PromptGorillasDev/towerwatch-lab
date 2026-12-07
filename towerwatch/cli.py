"""Command line for the tower fleet.

    python3 -m towerwatch status
    python3 -m towerwatch alerts
"""

import argparse
import json
from pathlib import Path

from . import alerts, events

FLEET_FILE = Path(__file__).resolve().parent.parent / "data" / "fleet.json"


def load_fleet() -> list[dict]:
    return json.loads(FLEET_FILE.read_text(encoding="utf-8"))["towers"]


def cmd_status(args) -> int:
    fleet = load_fleet()
    state = events.camera_state(events.read_all())
    online = sum(1 for t in fleet if state.get(t["id"], "online") == "online")
    print(f"Towers:  {len(fleet)}")
    print(f"Online:  {online}")
    print(f"Ofline:  {len(fleet) - online}")
    return 0


def cmd_alerts(args) -> int:
    for a in alerts.all_alerts(events.read_all()):
        print(f"{a.time:%Y-%m-%d %H:%M}  {a.tower}  {a.rule:<16} {a.detail}")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog="towerwatch", description="Tower fleet tools")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="how many towers are online").set_defaults(func=cmd_status)
    sub.add_parser("alerts", help="list all alerts").set_defaults(func=cmd_alerts)

    args = parser.parse_args(argv)
    return args.func(args)
