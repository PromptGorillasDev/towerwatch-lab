import unittest
from datetime import datetime, timedelta, timezone

from towerwatch.forecast import hours_left

T0 = datetime(2026, 12, 3, 12, 0, tzinfo=timezone.utc)


def series(start_percent, per_hour, hours):
    return [(T0 + timedelta(hours=h), start_percent + per_hour * h) for h in range(hours + 1)]


class HoursLeftTest(unittest.TestCase):
    def test_steady_decline(self):
        # 50% now-ish, losing 2% per hour: 20 hours to reach 10%
        readings = series(60, -2, 5)  # 60 -> 50
        self.assertEqual(hours_left(readings), 20)

    def test_faster_decline(self):
        readings = series(52, -3, 4)  # 52 -> 40, losing 3% per hour
        self.assertEqual(hours_left(readings), 10)


if __name__ == "__main__":
    unittest.main()
