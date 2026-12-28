# Tear osmolarity tester

**TNWISE 2026 · Biomedical engineering prototype**

How much does a change in the input signal move the displayed result? This project traces a pair of signed sensor codes through the original Colab formula. Across **17,020,881 slider positions**, the two-decimal display produces only **280.00** and **280.01**.

[Offline signal explorer](explorer.html) · [Colab notebook](experiment.ipynb) · [Python model](signal_model.py) · [Read-only register adapter](registers.py) · [Tests](test_signal.py)

> **Scope.** This software demonstrates a calculation. The coefficients are unverified examples. The outputs have no established physical units or diagnostic interpretation. No clinical samples, instrument logs or calibration records are bundled.

## Explore the calculation

Download the repository and open `explorer.html` in a browser. No server is required. Change the original three controls or choose a range endpoint. The plot isolates the small signal contribution that disappears when the display rounds the result. The register tab accepts an offline four-byte snapshot.

![Signal model at the original Colab defaults](preview.png)

### Why the display barely changes

The original notebook used the magnitude of the real and imaginary DFT codes. It scaled the reciprocal of that magnitude and applied a temperature correction. Substituting those steps gives the same final expression.

```text
magnitude = hypot(real, imaginary)
factor = 1 + 0.02 × (temperature_C − 25)
impedance_proxy = 1 / (1.05 × 10⁻⁸ × magnitude × factor)
output = 280 + 15.5 / impedance_proxy
```

The fixed offset contributes 280. At the default controls the entire signal adds only 0.002573. Even the largest permitted input adds less than 0.009. The original category logic would return the same category throughout this range. The revised interface displays the arithmetic and omits diagnosis and care recommendations.

| Control setting | Real | Imaginary | Temperature | Formula output | Two decimals |
|:--|--:|--:|--:|--:|--:|
| Lowest output | 1,000 | −1,000 | 20 °C | 280.000207 | 280.00 |
| Colab default | 15,000 | −5,000 | 25 °C | 280.002573 | 280.00 |
| Highest output | 30,000 | −30,000 | 40 °C | 280.008976 | 280.01 |

The two code sliders each have 291 positions. Temperature has 201. Of the resulting combinations, 11,493,599 round to 280.00 and 5,527,282 round to 280.01. These are counts of software input settings. They say nothing about the frequency of physical readings. See the [range audit](audit.json).

## Run and verify

The command-line tools require Python 3.10 or newer and use the standard library. From the repository root, run the following commands.

```bash
python signal_model.py
python signal_model.py --codes 15000 -5000 --temp 25
python signal_model.py --hex "3A 98 EC 78" --temp 25
python -m unittest -v
python audit.py
```

The final command enumerates the full slider grid and prints a JSON report. Compare it with `audit.json`. The notebook contains the calculation and original slider ranges. For a local notebook session, install the widget dependencies with `python -m pip install -r requirements.txt` in your Jupyter environment.

## What the register reader checks

The team’s Raspberry Pi script used an AD5933 over I²C. This revision separates data decoding from control of the device. [registers.py](registers.py) takes an existing bus reader and checks the data-ready bit before reading a completed, stationary point. It never opens a bus or starts a sweep. Frequency configuration, acquisition timing and temperature sensing are outside the scope of this demonstration.

The [AD5933 data sheet](https://www.analog.com/media/en/technical-documentation/data-sheets/AD5933.pdf) describes registers 0x94–0x97 and gives a worked example. The bytes `03 8B 02 04` decode to 907 and 516, giving a magnitude of 1,043.506. That example verifies the arithmetic only. See also [Analog Devices AN-1252](https://www.analog.com/en/resources/app-notes/an-1252.html) for the distinction between a gain factor and a calibrated measurement.

## Evidence and limits

- The model matches the original Colab arithmetic on all 84,681 real and imaginary slider pairs at 20, 25 and 40 °C. The revised implementation rejects zero magnitude and out-of-range inputs.
- The test suite checks byte order, negative codes, read order, readiness, numerical limits, and cleared notebook outputs. Bus tests use a software test double. No physical sensor was connected for this review.
- Retain the original coefficients as examples until their units, device settings and independent reference readings can be verified. A wider display range alone would not establish accuracy.
- This is a deterministic signal-processing project. There is no trained model, training dataset or accuracy benchmark.

## Team

| Contributor | Role |
|:--|:--|
| Varsha S Rao | Team lead and software developer |
| Pratiksha V P | Team member |
| Thanu Shri N | Team member |
| Dr. X Little Flower | Mentor |
