import unittest
from datetime import datetime, timezone

from towerwatch.events import Event, camera_state, latest_battery, parse_line

UTC = timezone.utc


class ParseLineTest(unittest.TestCase):
    def test_battery_line(self):
        e = parse_line("2026-12-03T07:20:00Z,TW-014,battery,level,63")
        self.assertEqual(e, Event(datetime(2026, 12, 3, 7, 20, tzinfo=UTC), "TW-014", "battery", "level", 63.0))

    def test_camera_line_has_no_value(self):
        e = parse_line("2026-12-03T07:15:00Z,TW-014,camera,offline,")
        self.assertIsNone(e.value)
        self.assertEqual(e.state, "offline")


class LatestTest(unittest.TestCase):
    def setUp(self):
        self.events = [
            parse_line("2026-12-03T07:00:00Z,TW-001,battery,level,50"),
            parse_line("2026-12-03T08:00:00Z,TW-001,battery,level,45"),
            parse_line("2026-12-03T07:30:00Z,TW-002,battery,level,80"),
            parse_line("2026-12-03T07:10:00Z,TW-002,camera,offline,"),
            parse_line("2026-12-03T07:40:00Z,TW-002,camera,online,"),
        ]

    def test_latest_battery(self):
        self.assertEqual(latest_battery(self.events), {"TW-001": 45.0, "TW-002": 80.0})

    def test_camera_state(self):
        self.assertEqual(camera_state(self.events), {"TW-002": "online"})


if __name__ == "__main__":
    unittest.main()
