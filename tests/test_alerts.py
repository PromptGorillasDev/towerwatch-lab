import unittest

from towerwatch.alerts import all_alerts, battery_alerts, camera_alerts
from towerwatch.events import parse_line


class AlertTest(unittest.TestCase):
    def test_battery_alert_once_per_drop(self):
        events = [parse_line(f"2026-12-03T0{h}:00:00Z,TW-001,battery,level,{p}")
                  for h, p in [(1, 22), (2, 19), (3, 18), (4, 25), (5, 15)]]
        self.assertEqual([a.detail for a in battery_alerts(events)], ["battery at 19%", "battery at 15%"])

    def test_short_outage_is_no_alert(self):
        events = [parse_line("2026-12-03T10:00:00Z,TW-001,camera,offline,"),
                  parse_line("2026-12-03T10:15:00Z,TW-001,camera,online,")]
        self.assertEqual(camera_alerts(events), [])

    def test_long_outage_is_an_alert(self):
        events = [parse_line("2026-12-03T10:00:00Z,TW-001,camera,offline,"),
                  parse_line("2026-12-03T10:16:00Z,TW-001,camera,online,")]
        self.assertEqual([a.rule for a in camera_alerts(events)], ["camera_offline"])

    def test_midnight_motion_is_intrusion(self):
        events = [parse_line("2026-12-03T00:30:00Z,TW-001,motion,detected,")]
        self.assertEqual([a.rule for a in all_alerts(events)], ["night_intrusion"])


if __name__ == "__main__":
    unittest.main()
