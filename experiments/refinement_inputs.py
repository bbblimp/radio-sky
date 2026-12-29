"""Create the F32 parity cases and F33 paired challenges without search labels in the samples."""

import csv
from pathlib import Path

import numpy as np

from experiments.drift_search import (CASES, FFT, N, PG, SAMPLE_RATE, inputs, signs, time_axis, tone)
from experiments.fg_trials import KEYS, sources
from experiments.refine_drift import fresh

ROOT = Path("out/refine")
ENERGIES = (64, 128, 512)


def parity():
    for key, case, data, centre in inputs():
        yield key, case, data, centre, CASES[case]
    for i, key in enumerate(PG):
        for _, case, packed, rate, centre in fresh(i, key):
            yield key, case, packed, centre, rate


def challenge(source):
    i = KEYS.index(source.key)
    if source.rate != SAMPLE_RATE:
        raise ValueError("Wrong sample rate")
    x = source.restore(33000+i) / np.sqrt(2)
    t = time_axis(N, source.rate)
    interference = tone(t, 30000*source.rate/FFT, 0)*np.sqrt(256/N)
    yield "original", -1, signs(x), None, None
    yield "interference", -1, signs(x+interference), None, None
    for j in range(8):
        rng = np.random.default_rng([260332, i, j])
        centre = rng.uniform(8000, 25000)
        rate = rng.uniform(-.18, .18)
        phase = rng.uniform(0, 2*np.pi)
        wave = tone(t, centre*source.rate/FFT, rate)*np.exp(1j*phase)
        for energy in ENERGIES:
            y = wave*np.sqrt(energy/N)
            yield str(energy), j, signs(x+y), centre, rate
            if energy == 128:
                yield "crowded", j, signs(x+y+interference), centre, rate


def samples():
    for key, case, packed, centre, rate in parity():
        yield key, case, -1, packed, centre, rate
    for source in sources():
        for case, j, packed, centre, rate in challenge(source):
            yield source.key, case, j, packed, centre, rate


def export():
    ROOT.mkdir(exist_ok=True, parents=True)
    with (ROOT/"fixtures.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("id", "source", "case", "placement", "centre", "rate"))
        for idx, (key, case, j, packed, centre, rate) in enumerate(samples()):
            if packed.shape != (N, 2) or packed.dtype != np.int8:
                raise ValueError("Invalid fixture")
            packed.tofile(ROOT/f"{idx}.bin")
            out.writerow((idx, key, case, j, centre, rate))


if __name__ == "__main__":
    export()
