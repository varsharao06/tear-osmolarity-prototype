"""TNWISE signal calculation from the original Colab controls. No clinical units."""
from dataclasses import asdict, dataclass
from math import hypot, isfinite
import argparse
import json

GAIN = 1.05e-8
SLOPE = 15.5
OFFSET = 280.0
COEFFICIENT = 0.02
REFERENCE_C = 25.0
DEFAULTS = (15000, -5000, 25.0)


@dataclass(frozen=True)
class Result:
    magnitude: float
    factor: float
    raw_impedance: float
    adjusted_impedance: float
    increment: float
    output: float


def calculate(real, imaginary, temperature_c):
    """Preserve the prototype's numeric convention without assigning physical units."""
    if any(isinstance(v, bool) or not isinstance(v, int) or not -32768 <= v <= 32767
           for v in (real, imaginary)):
        raise ValueError("Both DFT components must be signed 16-bit integers.")
    if (isinstance(temperature_c, bool) or not isinstance(temperature_c, (float, int))
            or not isfinite(temperature_c) or not 20 <= temperature_c <= 40):
        raise ValueError("Use the notebook temperature range of 20 to 40 °C.")
    magnitude = hypot(real, imaginary)
    if magnitude == 0:
        raise ValueError("Zero magnitude cannot be inverted.")
    factor = 1 + COEFFICIENT * (temperature_c - REFERENCE_C)
    raw = 1 / (GAIN * magnitude)
    adjusted = raw / factor
    increment = SLOPE / adjusted
    return Result(magnitude, factor, raw, adjusted, increment, OFFSET + increment)


def decode_registers(data):
    """Decode a four-byte snapshot of 0x94–0x97, most significant byte first."""
    if not isinstance(data, bytes) or len(data) != 4:
        raise ValueError("Supply the four bytes in register order.")
    return int.from_bytes(data[:2], "big", signed=True), int.from_bytes(data[2:], "big", signed=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--codes", type=int, nargs=2, metavar=("REAL", "IMAG"))
    group.add_argument("--hex", help="Four bytes from registers 0x94 to 0x97, in hex")
    parser.add_argument("--temp", type=float, default=DEFAULTS[2])
    args = parser.parse_args()
    try:
        codes = decode_registers(bytes.fromhex(args.hex)) if args.hex is not None else args.codes or DEFAULTS[:2]
        result = calculate(*codes, args.temp)
    except ValueError as error:
        parser.error(str(error))
    print(json.dumps(dict(real=codes[0], imaginary=codes[1], temperature_c=args.temp,
                          interpretation="Uncalibrated formula only", **asdict(result)), indent=2))


if __name__ == "__main__":
    main()
