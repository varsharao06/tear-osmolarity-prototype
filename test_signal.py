import json
import math
from pathlib import Path
import unittest
from unittest.mock import Mock, call
from registers import read_completed_point
from signal_model import DEFAULTS, OFFSET, calculate, decode_registers
from audit import LOW, HIGH, FACTORS


class SignalTests(unittest.TestCase):
    def test_original_default(self):
        r = calculate(*DEFAULTS)
        self.assertAlmostEqual(r.adjusted_impedance, 6023.386019368342)
        self.assertAlmostEqual(r.output, 280.00257330344596)
        self.assertEqual(r.raw_impedance, r.adjusted_impedance)

    def test_register_example(self):
        # Analog Devices AD5933, Rev. F, worked magnitude example.
        pair = decode_registers(bytes.fromhex("03 8B 02 04"))
        self.assertEqual(pair, (907, 516))
        self.assertAlmostEqual(math.hypot(*pair), 1043.506, places=3)

    def test_signed_components(self):
        self.assertEqual(decode_registers(bytes.fromhex("3A 98 EC 78")), DEFAULTS[:2])
        self.assertEqual(decode_registers(bytes.fromhex("80 00 7F FF")), (-32768, 32767))

    def test_bad_snapshot(self):
        for value in (b"", b"123", b"12345", "3A98EC78"):
            with self.assertRaises(ValueError):
                decode_registers(value)

    def test_no_ready_point(self):
        bus = Mock()
        bus.read_byte_data.return_value = 0
        with self.assertRaises(RuntimeError):
            read_completed_point(bus)
        self.assertEqual(bus.mock_calls, [call.read_byte_data(13, 143)])

    def test_read_order(self):
        bus = Mock()
        bus.read_byte_data.side_effect = (2, 3, 139, 2, 4)
        self.assertEqual(read_completed_point(bus), (907, 516))
        self.assertEqual(bus.mock_calls, [call.read_byte_data(13, n)
                                         for n in (143, 148, 149, 150, 151)])

    def test_invalid_inputs(self):
        for triple in [(0, 0, 25), (32768, 2, 25), (1, -32769, 25), (1, 1, float("nan")),
                       (1, 1, 19.9), (1, 1, 40.1), (1.5, 1, 25), (True, 1, 25)]:
            with self.assertRaises(ValueError):
                calculate(*triple)

    def test_sign_invariance(self):
        self.assertEqual(calculate(15000, 5000, 25), calculate(*DEFAULTS))

    def test_compensation(self):
        self.assertEqual(len(FACTORS), 201)
        self.assertAlmostEqual(calculate(15000, -5000, 40).increment /
                               calculate(*DEFAULTS).increment, 1.3)

    def test_range(self):
        saved = json.loads(Path(__file__).with_name("audit.json").read_text())
        self.assertEqual(saved["combinations"], 291 * 291 * 201)
        self.assertEqual(sum(saved["display_counts"].values()), saved["combinations"])
        self.assertEqual(set(saved["display_counts"]), {"280.00", "280.01"})
        self.assertAlmostEqual(saved["minimum"], calculate(*LOW).output)
        self.assertAlmostEqual(saved["maximum"], calculate(*HIGH).output)
        self.assertLess(saved["maximum"] - OFFSET, 0.009)

    def test_notebook_cleared(self):
        nb = json.loads(Path(__file__).with_name("experiment.ipynb").read_text())
        self.assertTrue(all(not c.get("outputs") and not c.get("attachments") for c in nb["cells"]))


if __name__ == "__main__":
    unittest.main()
