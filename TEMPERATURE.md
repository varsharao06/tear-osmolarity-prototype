# TNWISE display sensitivity to temperature

**TNWISE 2026 · Team project**

| Contributor | Role |
|:--|:--|
| Varsha S Rao | Team lead and software developer |
| Pratiksha V P | Team member |
| Thanu Shri N | Team member |
| Dr. X Little Flower | Mentor |

## When does the last digit change?

Holding both input codes fixed and moving the temperature from 20 to 40 °C changes the two-decimal display for **37,494 of 84,681 code pairs (44.28%)**. The other 47,187 pairs keep the same displayed value throughout the sweep.

| Display across the temperature range | Code pairs |
|:---|---:|
| Always 280.00 | 39,470 |
| Changes from 280.00 to 280.01 | 37,494 |
| Always 280.01 | 7,717 |

The default codes keep the display at 280.00 throughout the sweep. The underlying formula output still changes before rounding.

## How temperature shifts the counts

| Temperature | Display 280.00 | Display 280.01 |
|:---|---:|---:|
| 20 °C | 76,964 | 7,717 |
| 25 °C | 67,934 | 16,747 |
| 30 °C | 56,038 | 28,643 |
| 35 °C | 46,706 | 37,975 |
| 40 °C | 39,470 | 45,211 |

Each row counts all 291 × 291 code pairs once. The table describes the prototype's software controls. These counts do not represent measured samples or the likelihood of a physical reading.

## How the audit works

The [signal model](signal_model.py) uses a positive temperature coefficient. At each allowed code pair, increasing temperature raises the unrounded formula output. The two-decimal display can cross the rounding boundary at most once.

For each pair the script finds the first temperature step that displays 280.01. It totals those transitions across all 201 steps of 0.1 °C. The counts across 17,020,881 slider combinations must match the [existing grid audit](audit.json).

The coefficients are unverified examples. No hardware or patient data were used. The results establish neither calibration nor physical measurement accuracy.

## Reproduce the calculation

Use Python 3.10 or later in the original repository with its existing signal_model.py and audit.json files.

```sh
python temperature_audit.py
python -m unittest -v test_temperature_audit
```

The script prints counts in temperature order from 20 to 40 °C. The tests compare five temperatures directly against the full code grid, verify the aggregate totals and check the original default controls.
