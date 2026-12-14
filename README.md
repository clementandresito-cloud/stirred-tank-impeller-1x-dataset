# Stirred-tank impeller vibration with a once-per-revolution mark: five media, two faults

Data set of the article *"Impeller damage detection in a stirred tank with a changing, unmeasured medium: 1X phasor distance to a
healthy reference and a measured rule for reusing that reference"* (M. Clemente Huamán, J. De la Cruz Cóndor and
J. A. Carrizales Navarro, Universidad Peruana de Ciencias Aplicadas, submitted to *Measurement Science and Technology*).

83 recordings (2.76 h) of a laboratory stirred tank with a submerged Rushton impeller driven at 55 Hz, in five media
(air, water and three carboxymethyl cellulose preparations), with the impeller healthy, with an added mass and with a
removed blade. Each recording contains triaxial vibration at 1 kHz, the times of a once-per-revolution mark, motor current,
and the drive frequency and torque.

## Contents

```
index.csv            one row per recording: file, session, date, medium, state, position, use, duration, torque, SHA-256
media.csv            the five media: CMC concentration, apparent viscosity and healthy drive torque
phasor_1x.py         example: 1X phasor per window and the N3 score of the article
data/
  main_2026-11-26/               main session (50 recordings; sets the limits and the detection results)
    air/ water/ cmc50/ cmc75/ cmc100/   per medium: 3 healthy, 3 removed blade, 3 added mass (120 s each)
    end_of_day/                         one 5 min healthy recording per medium, 3.8-12.8 h after calibration
  positions_2026-11-27_28/       position sessions (33 recordings; evaluated with frozen limits)
    air/ water/ cmc75/                  3 healthy (120 s) + each fault at 0, 90, 180 and 270 deg (80 s)
```

Each recording is a pair of files:

* `<name>.csv`: one row per sample (1 kHz). The first line is a comment (`#`) with the acquisition metadata, in the
  original Spanish labels (`fluid=agua` water, `aire` air; `cond=SANO` healthy, `SINALETA` removed blade, `MASA1` added
  mass).
* `<name>_key.csv`: column `t_us`, the time of each once-per-revolution mark (one per shaft revolution).

## Columns of `<name>.csv`

| Column | Unit | Description |
|---|---|---|
| `t_us` | µs | Time of the sample (acquisition-board clock; same clock as `_key.csv`) |
| `ax_raw` | counts | Acceleration, axis **X (radial)**. ADXL345, ±16 g full resolution: 1 count = 0.0039 g = 0.038246 m/s² |
| `ay_raw` | counts | Acceleration, axis **Y (axial**, along the shaft) |
| `az_raw` | counts | Acceleration, axis **Z (radial**, perpendicular to X) |
| `acs_raw` | — | Unused channel (always 0) |
| `sct_raw` | counts | Motor phase current, SCT-013-030 through an ADS1115 (860 S/s, held at 1 kHz): current [A] = counts × 62.5e-6 × 6.70 |
| `vfd_hz` | Hz | Output frequency of the PowerFlex 40 drive, polled by Modbus at about 5 Hz (held between polls) |
| `vfd_torque_Nm` | N·m | Torque estimated by the drive, polled at about 5 Hz |

The mark is an inductive proximity sensor (LJ12A3) facing a set screw on the shaft coupling; the shaft angle is θ = 0 at
each mark. The shaft turns at about 27.3 Hz (column `shaft_hz_median` of `index.csv`).

## Rig and faults

Rushton impeller (six blades, 100 mm) in an unbaffled 13 L PMMA tank, 0.5 HP induction motor with a rigid coupling, drive
set to 55 Hz. Faults: an added mass of 10 g at 40 mm from the axis, and one blade removed. Media: air, water and CMC
solutions of 6.25, 9.38 and 12.50 g/L (`cmc50`, `cmc75`, `cmc100`); see `media.csv`. The apparent viscosity was measured
with a falling sphere at a low shear rate (7-20 1/s) and is approximate; the CMC75 used on 27 Nov was prepared the day
before and carried less load than on 26 Nov. The sensor, the mark and the impeller mounting were not changed between
sessions. In the position sessions the faulty impeller was turned on the shaft to 0, 90, 180 and 270 deg
(0 deg = position of 26 Nov).

## How the recordings are used in the article

* Reference of each medium: the complex mean of the 1X phasors of the 5 s windows that start between 30 and 90 s of
  `healthy_<medium>_1`. That recording is evaluated only from 95 s (column `use` of `index.csv`).
* Limits: uX = 0.123 and uY = 0.378 (relative distance to the reference), fault when S ≥ 1 in 5 consecutive windows of
  5 s evaluated every 1 s.
* The position sessions did not enter any limit.

## Example

```
pip install numpy pandas
python phasor_1x.py data/main_2026-11-26/water/added_mass_water_1.csv data/main_2026-11-26/water/healthy_water_1.csv
```

prints the 1X phasor of each window and the N3 score. It is a minimal version of the method: the code used in the
article also removes isolated accelerometer spikes and reconstructs missing marks, so individual values may differ
slightly.

## Licence and citation

Data: CC BY 4.0. Code (`phasor_1x.py`): MIT. See `LICENSE`. Please cite the article and this data set:

Clemente Huamán M, De la Cruz Cóndor J and Carrizales Navarro J A 2026 Stirred-tank impeller vibration with a
once-per-revolution mark: five media, two faults (v1.0.0) [Data set] Zenodo https://doi.org/10.5281/zenodo.25175090

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25175090.svg)](https://doi.org/10.5281/zenodo.25175090)
