"""Decode raw telemetry frames from the tower sensors.

The frame format is described in docs/telemetry-spec.md.
The tests are in tests/test_telemetry.py.

Not implemented yet: that is exercise 03.
"""


class FrameError(ValueError):
    """Raised when a frame can't be decoded. The message says why."""


def decode_frame(frame: str) -> dict:
    """Decode one frame, given as hex text, into a dict.

    See docs/telemetry-spec.md for the format and the dict per frame type.
    """
    raise NotImplementedError


def decode_stream(text: str) -> tuple[list[dict], list[tuple[int, str]]]:
    """Decode a dump with one frame per line.

    Returns (frames, errors). errors holds (line_number, message) for every
    line that could not be decoded. Line numbers start at 1.
    Blank lines and lines starting with '#' are skipped.
    """
    raise NotImplementedError
