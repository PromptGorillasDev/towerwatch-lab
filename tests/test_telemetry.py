import json
import unittest
from pathlib import Path

from towerwatch.telemetry import FrameError, decode_frame, decode_stream

DATA = Path(__file__).resolve().parent.parent / "data"


class DecodeFrameTest(unittest.TestCase):
    def test_battery(self):
        self.assertEqual(decode_frame("A5 01 02 2E E0 CD"),
                         {"type": "battery", "millivolts": 12000, "percent": 56})

    def test_spaces_and_case_do_not_matter(self):
        self.assertEqual(decode_frame("a501022ee0cd"), decode_frame("A5 01 02 2E E0 CD"))

    def test_battery_is_clamped(self):
        self.assertEqual(decode_frame("A5 01 02 32 C8 F9")["percent"], 100)  # 13000 mV
        self.assertEqual(decode_frame("A5 01 02 2A 30 19")["percent"], 0)  # 10800 mV

    def test_temperature_positive(self):
        self.assertEqual(decode_frame("A5 02 02 00 6C 6C"), {"type": "temperature", "celsius": 10.8})

    def test_temperature_negative(self):
        self.assertEqual(decode_frame("A5 02 02 FF DD 22"), {"type": "temperature", "celsius": -3.5})

    def test_tilt(self):
        self.assertEqual(decode_frame("A5 03 02 01 0C 0C"), {"type": "tilt", "alarm": True, "degrees": 12})

    def test_tilt_ignores_reserved_bits(self):
        self.assertEqual(decode_frame("A5 03 02 82 05 86"), {"type": "tilt", "alarm": False, "degrees": 5})

    def test_door(self):
        self.assertEqual(decode_frame("A5 04 01 01 04"), {"type": "door", "open": True})

    def test_bad_start_byte(self):
        with self.assertRaisesRegex(FrameError, "^bad start byte$"):
            decode_frame("A4 01 02 2E E0 CD")

    def test_not_hex(self):
        with self.assertRaisesRegex(FrameError, "^bad start byte$"):
            decode_frame("hello")

    def test_length_mismatch(self):
        with self.assertRaisesRegex(FrameError, "^length mismatch$"):
            decode_frame("A5 02 02 00")

    def test_bad_checksum(self):
        with self.assertRaisesRegex(FrameError, "^bad checksum$"):
            decode_frame("A5 01 02 2E E0 00")

    def test_unknown_type(self):
        with self.assertRaisesRegex(FrameError, "^unknown type 0x05$"):
            decode_frame("A5 05 01 01 05")

    def test_bad_door_value(self):
        with self.assertRaisesRegex(FrameError, "^bad door value 2$"):
            decode_frame("A5 04 01 02 07")


class DecodeStreamTest(unittest.TestCase):
    def test_real_dump(self):
        frames, errors = decode_stream((DATA / "frames.txt").read_text(encoding="utf-8"))
        expected = json.loads((DATA / "frames_expected.json").read_text(encoding="utf-8"))
        self.assertEqual(frames, expected["frames"])
        self.assertEqual([list(e) for e in errors], expected["errors"])


if __name__ == "__main__":
    unittest.main()
