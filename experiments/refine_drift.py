"""F28. Refine the winning coarse drift, retaining the same localisation test."""

import csv
from functools import lru_cache
import sys

import numpy as np

from experiments.drift_search import (FFT, N, PG, RATES, SAMPLE_RATE, Recording, inputs,
                                      reference, signs, time_axis, tone)

STEP = .00125
OFFSETS = np.arange(-16, 17)*STEP


@lru_cache(maxsize=1)
def rotations():
    phase = -1j*np.pi*time_axis(N, SAMPLE_RATE)**2
    return (np.exp(RATES[:, None]*phase),
            np.exp(OFFSETS[:, None]*phase))


def scan(packed):
    coarse, local = rotations()
    peaks = list(reference(packed, coarse, FFT))
    index = max(range(len(RATES)), key=lambda i: peaks[i][1])
    first = RATES[index], *peaks[index]
    best = first
    trials = len(peaks)
    for shift, correction in zip(OFFSETS, local):
        rate = first[0] + shift
        if shift == 0 or abs(rate) > .20 + 1e-12:
            continue
        candidate, = reference(packed, [coarse[index]*correction], FFT)
        trials += 1
        if candidate[1] > best[2]:
            best = rate, *candidate
    return first, best, trials


def fresh(i, key):
    x = Recording.load(key).restore(28000+i)/np.sqrt(2)
    t = time_axis(N, SAMPLE_RATE)
    for j in range(8):
        rng = np.random.default_rng([260280, i, j])
        centre = rng.uniform(8000, 25000)
        rate = rng.uniform(-.18, .18)
        phase = rng.uniform(0, 2*np.pi)
        y = np.exp(1j*phase)*tone(t, centre*SAMPLE_RATE/FFT, rate)*np.sqrt(512/N)
        yield key, f"new{j}", signs(x+y), rate, centre


def hit(rate, centre, peak):
    return abs(centre-peak[1]) <= .5 and abs(rate-peak[0]) <= .01+1e-12


def row(key, case, rate, centre, result, control):
    first, best, count = result
    scores = [""]*4 if rate is None else [
        int(hit(rate, centre, p)) for p in (first, best, control[0], control[1])]
    return (key, case, rate, centre, round(first[0], 6), first[1], round(first[2], 8),
            round(best[0], 6), best[1], round(best[2], 8), count, *scores)


def study():
    from experiments.drift_search import CASES
    with open("results/drift-search.csv") as f:
        baseline = list(csv.DictReader(f))
    control = {}
    for key, case, packed, centre in inputs():
        result = scan(packed)
        best = max((r for r in baseline if (r["source"], r["case"]) == (key, case)),
                   key=lambda r: float(r["ref_score"]))
        rate, index, value = result[0]
        if (float(best["trial_rate"]) != rate or int(best["ref_bin"]) != index or
                abs(float(best["ref_score"]) - value) > 1e-7):
            raise ValueError(f"F27 mismatch for {key} {case}")
        if centre is None:
            control[key] = result
        yield row(key, case, CASES[case], centre, result, control[key])
    for i, key in enumerate(PG):
        for _, case, packed, rate, centre in fresh(i, key):
            yield row(key, case, rate, centre, scan(packed), control[key])


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("source", "case", "truth_rate", "truth_bin", "coarse_rate", "coarse_bin",
                  "coarse_score", "fine_rate", "fine_bin", "fine_score", "trials",
                  "coarse_hit", "fine_hit", "coarse_absent", "fine_absent"))
    out.writerows(study())
