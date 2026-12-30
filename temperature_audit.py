"""Count display changes across the original temperature slider, without sensor data."""

import json
from bisect import bisect_left
from itertools import accumulate
from pathlib import Path

from signal_model import calculate

TICKS = range(200, 401)
CODES = range(1000, 30001, 100)
REFERENCE = Path(__file__).with_name("audit.json")


def display(real, imaginary, tick):
    label = format(calculate(real, imaginary, tick / 10).output, ".2f")
    if label not in ("280.00", "280.01"):
        raise ValueError("Unexpected display range")
    return label


def summarize():
    # The positive temperature coefficient makes the rounded output nondecreasing.
    # The last bin holds pairs that never reach 280.01.
    first = [0] * (len(TICKS) + 1)
    for real in CODES:
        for magnitude in CODES:
            index = bisect_left(
                TICKS, "280.01", key=lambda tick: display(real, -magnitude, tick)
            )
            first[index] += 1
    upper = list(accumulate(first[:-1]))
    return {
        "pairs": sum(first),
        "always_lower": first[-1],
        "always_upper": first[0],
        "switching": sum(first[1:-1]),
        "upper_counts": upper,
    }


def verify(report, reference):
    total = report["pairs"] * len(TICKS)
    high = sum(report["upper_counts"])
    if total != reference["combinations"] or reference["display_counts"] != {
        "280.00": total - high,
        "280.01": high,
    }:
        raise ValueError("Display counts disagree with the existing audit")


if __name__ == "__main__":
    result = summarize()
    verify(result, json.loads(REFERENCE.read_text(encoding="utf-8")))
    print(json.dumps(result, indent=2))
