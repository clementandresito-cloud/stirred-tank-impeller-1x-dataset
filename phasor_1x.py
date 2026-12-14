#!/usr/bin/env python3
"""1X phasor per window and N3 score (minimal version of the method of the article).

usage: python phasor_1x.py <recording.csv> <healthy_reference.csv>

For each 5 s window (5000 samples) evaluated every 1 s, the shaft angle is interpolated between once-per-revolution
marks (theta = 0 at the mark) and a(t) = c0 + b cos(theta) + c sin(theta) is fitted by least squares on each axis.
The 1X phasor is Z = (b - j c) / sqrt(2): |Z| is the RMS amplitude of the 1X component and arg Z its phase.
The reference Z0 is the mean phasor of the windows that start between 30 and 90 s of the healthy recording.
d = |Z - Z0| / |Z0| per axis, S = max(dX / uX, dY / uY), fault when S >= 1 in 5 consecutive windows.

The code of the article also removes isolated accelerometer spikes and reconstructs missing marks; this example does
not, so individual values may differ slightly.

MIT License. Copyright (c) 2026 M. Clemente Huamán, J. De la Cruz Cóndor, J. A. Carrizales Navarro.
"""
import sys
import numpy as np
import pandas as pd

FS = 1000                       # Hz
N_WIN, STEP = 5000, 1000        # 5 s window evaluated every 1 s
COUNTS_TO_MS2 = 0.0039 * 9.80665
U = {"X": 0.123, "Y": 0.378}    # limits of the article (relative distance)
N_CONFIRM = 5


def load(path):
    a = pd.read_csv(path, comment="#")
    k = pd.read_csv(path[:-4] + "_key.csv")["t_us"].to_numpy(float)
    return a, k


def phasors(path):
    """Returns (window start [s], phasors (n, 3) complex in m/s2 RMS, columns X, Y, Z)."""
    a, k = load(path)
    t = a["t_us"].to_numpy(float)
    acc = a[["ax_raw", "ay_raw", "az_raw"]].to_numpy(float) * COUNTS_TO_MS2
    starts, out = [], []
    for i0 in range(0, len(t) - N_WIN + 1, STEP):
        tw, aw = t[i0:i0 + N_WIN], acc[i0:i0 + N_WIN]
        j = np.searchsorted(k, tw, side="right") - 1
        ok = (j >= 0) & (j < len(k) - 1)
        if ok.mean() < 0.9:
            continue
        j, tw, aw = j[ok], tw[ok], aw[ok]
        theta = 2 * np.pi * (tw - k[j]) / (k[j + 1] - k[j])
        M = np.column_stack([np.ones_like(theta), np.cos(theta), np.sin(theta)])
        c = np.linalg.lstsq(M, aw, rcond=None)[0]
        starts.append((t[i0] - t[0]) / 1e6)
        out.append((c[1] - 1j * c[2]) / np.sqrt(2))
    return np.array(starts), np.array(out)


def main(rec, ref):
    s_ref, z_ref = phasors(ref)
    z0 = z_ref[(s_ref >= 30) & (s_ref <= 90)].mean(axis=0)
    s, z = phasors(rec)
    d = np.abs(z - z0) / np.abs(z0)
    S = np.maximum(d[:, 0] / U["X"], d[:, 1] / U["Y"])
    print("reference: |Z0| X = %.4f m/s2, Y = %.4f m/s2" % tuple(np.abs(z0[:2])))
    print(" start_s   |Z|X    phaseX   |Z|Y    phaseY     dX     dY      S")
    run, confirmed = 0, None
    for si, zi, di, Si in zip(s, z, d, S):
        run = run + 1 if Si >= 1 else 0
        if run == N_CONFIRM and confirmed is None:
            confirmed = si + N_WIN / FS
        print("%7.0f  %6.4f  %7.1f  %6.4f  %7.1f  %6.3f %6.3f %6.2f" % (
            si, abs(zi[0]), np.degrees(np.angle(zi[0])), abs(zi[1]), np.degrees(np.angle(zi[1])), di[0], di[1], Si))
    print("median S = %.2f; " % np.median(S) + (
        "FAULT confirmed at %.0f s" % confirmed if confirmed is not None else "no fault confirmed"))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
