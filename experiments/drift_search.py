"""F27. Matched stationary and drifting tones, and an independent complex128 search."""

import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from experiments.dual_search import PG, signs
from experiments.inject import N, tone
from experiments.recordings import Recording

ROOT = Path("out/drift")
FFT = 65536
RATES = np.arange(-10, 11)*.02
SAMPLE_RATE = 9765.625
CASES = {"original": None, "zero": 0., "slow": .06, "fast": -.16, "offgrid": .07}


def time_axis(n, sample_rate):
    return (np.arange(n) - n/2)/sample_rate


def inputs():
    for i, key in enumerate(PG):
        source = Recording.load(key)
        if source.rate != SAMPLE_RATE:
            raise ValueError("Unexpected sampling rate")
        x = source.restore(27000+i)/np.sqrt(2)
        rng = np.random.default_rng([260270, i])
        centre = int(rng.integers(8000, 25001))
        phase = rng.uniform(0, 2*np.pi)
        t = time_axis(N, source.rate)
        for case, rate in CASES.items():
            if rate is None:
                yield key, case, signs(x), None
            else:
                y = tone(t, centre*source.rate/FFT, rate)*np.exp(1j*phase)*np.sqrt(512/N)
                yield key, case, signs(x+y), centre


def reference(packed, coeff, length):
    x = (packed[:, 0] + 1j*packed[:, 1])/np.sqrt(2)
    for rot in coeff:
        spectra = np.fft.fft((x*rot).reshape(-1, length), axis=1)
        powers = (abs(spectra)**2).sum(axis=0)/length
        index = powers.argmax()
        yield index, powers[index]


def winning(rate, centre, index, step):
    return int(centre == index and abs(rate-step) <= .01+1e-12)


def study(export):
    ROOT.mkdir(parents=True, exist_ok=True)
    if not export:
        with (ROOT/"native.csv").open() as f:
            rows = list(csv.DictReader(f))
        expected = [(k, c, i) for k in PG for c in CASES for i in range(len(RATES))]
        if [(r["source"], r["case"], int(r["trial"])) for r in rows] != expected:
            raise ValueError("Missing, duplicate or reordered native trials")
        coeff = np.exp(-1j*np.pi*RATES[:, None]*time_axis(N, SAMPLE_RATE)**2)
    for key, case, packed, centre in inputs():
        path = ROOT/f"{key}-{case}.bin"
        if export:
            packed.tofile(path)
            continue
        if packed.tobytes() != path.read_bytes():
            raise ValueError(f"Stale fixture {path}")
        batch, rows = rows[:len(RATES)], rows[len(RATES):]
        peaks = list(reference(packed, coeff, FFT))
        truth = CASES[case]
        for field in ("cpu_ms", "gpu_ms"):
            times = {float(r[field]) for r in batch}
            if len(times) != 1 or not 0 < times.pop() < np.inf:
                raise ValueError("Invalid batch time")
        for r, (index, power), rate in zip(batch, peaks, RATES):
            for method in ("cpu", "gpu"):
                if not (0 <= int(r[method+"_bin"]) < FFT and 0 < float(r[method+"_score"]) < np.inf):
                    raise ValueError("Malformed peak")
            yield (key, case, "" if truth is None else truth, centre if centre is not None else "",
                   round(rate, 2), index, round(power, 9), r["cpu_bin"], r["cpu_score"],
                   r["gpu_bin"], r["gpu_score"], r["cpu_ms"], r["gpu_ms"])


def summarize(batch):
    """Return one row per implementation, with the best trial and its recovery."""
    for method in ("ref", "cpu", "gpu"):
        best = max(batch, key=lambda r: float(r[method+"_score"]))
        hit = None if best["truth_rate"] == "" else winning(
            float(best["truth_rate"]), int(best["truth_bin"]),
            int(best[method+"_bin"]), float(best["trial_rate"]))
        yield float(best["trial_rate"]), int(best[method+"_bin"]), hit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", action="store_true")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    if not args.export:
        writer.writerow(("source", "case", "truth_rate", "truth_bin", "trial_rate", "ref_bin",
                         "ref_score", "cpu_bin", "cpu_score", "gpu_bin", "gpu_score", "cpu_ms", "gpu_ms"))
    writer.writerows(study(args.export))
