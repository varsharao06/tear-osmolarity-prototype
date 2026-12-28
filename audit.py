"""Count display outcomes over the exact Colab slider grid. No observations are generated."""
import json
from pathlib import Path
from signal_model import calculate, DEFAULTS, OFFSET, SLOPE

LOW = (1000, -1000, 20.0)
HIGH = (30000, -30000, 40.0)


def audit():
    counts = {}
    for real in range(1000, 30001, 100):
        for imaginary in range(-30000, -999, 100):
            raw = calculate(real, imaginary, 25.0).raw_impedance
            for factor in FACTORS:
                output = OFFSET + SLOPE / (raw / factor)
                label = f"{output:.2f}"
                counts[label] = counts.get(label, 0) + 1
    return {"scope": "Arithmetic over slider positions only",
            "combinations": sum(counts.values()), "display_counts": dict(sorted(counts.items())),
            "minimum": calculate(*LOW).output, "maximum": calculate(*HIGH).output,
            "default": calculate(*DEFAULTS).output}


FACTORS = tuple(calculate(1000, -1000, t / 10).factor for t in range(200, 401))

if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
