"""Battery forecast: how many hours until a tower runs flat.

Ticket T-104 describes what this should do. Not implemented yet: that is exercise 05.
"""

from datetime import datetime


def hours_left(readings: list[tuple[datetime, float]]) -> int | None:
    """Hours until the battery reaches 10 percent, or None if we can't tell.

    readings: (time, percent) pairs, in any order.
    """
    raise NotImplementedError
