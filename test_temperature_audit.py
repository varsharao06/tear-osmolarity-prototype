"""Regression tests over the existing software controls and aggregate reference."""

import json
import unittest

from temperature_audit import CODES, REFERENCE, TICKS, display, summarize, verify


class TemperatureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result = summarize()

    def test_partition(self):
        r = self.result
        self.assertEqual(r["pairs"], 84681)
        self.assertEqual(
            r["always_lower"] + r["always_upper"] + r["switching"], r["pairs"]
        )

    def test_endpoints(self):
        r = self.result
        self.assertEqual(
            (r["always_lower"], r["always_upper"], r["switching"]), (39470, 7717, 37494)
        )
        self.assertEqual(r["upper_counts"][-1] - r["upper_counts"][0], r["switching"])

    def test_monotone(self):
        counts = self.result["upper_counts"]
        self.assertEqual(len(counts), 201)
        self.assertEqual(sorted(counts), counts)

    def test_full_grid_totals(self):
        verify(self.result, json.loads(REFERENCE.read_text(encoding="utf-8")))

    def test_direct_slices(self):
        for tick in (200, 250, 300, 350, 400):
            count = sum(display(x, -y, tick) == "280.01" for x in CODES for y in CODES)
            self.assertEqual(count, self.result["upper_counts"][TICKS.index(tick)])

    def test_default_codes(self):
        self.assertEqual({display(15000, -5000, t) for t in TICKS}, {"280.00"})

    def test_stale_reference(self):
        reference = json.loads(REFERENCE.read_text(encoding="utf-8"))
        reference["display_counts"]["280.00"] -= 1
        with self.assertRaisesRegex(ValueError, "disagree"):
            verify(self.result, reference)


if __name__ == "__main__":
    unittest.main()
