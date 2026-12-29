"""Paired Monte Carlo on complex sums in trial frequency and pulse phase bins."""

import csv
import sys

import numpy as np

TRIALS = 30000
BINS = 8
CHANNELS = 16
ENERGY = 16
METHODS = ("whole", "folded", "one_slip", "combined")


def scores(x, variance):
    """Each of eight time blocks has eight phase bins and all trial channels."""
    total = x.sum(axis=(1, 2))
    whole = abs(total)**2 / (BINS*variance.sum())
    folded = abs(x.sum(axis=1))**2 / (BINS*variance[None, :, None])
    # Timing error accumulating one full period over the observation.
    shifted = sum(np.roll(x[:, i], i, axis=1) for i in range(BINS))
    slipped = abs(shifted)**2 / variance.sum()
    best_phase = folded.max(axis=1)
    # Each normalized power has a unit exponential null. Penalise the eight
    # phase choices, then calibrate the joint maximum on independent noise.
    combined = np.maximum(whole, best_phase - np.log(BINS))
    channels = np.stack((whole, best_phase, slipped.max(axis=1), combined), axis=1)
    return channels.max(axis=2), channels.argmax(axis=2)


def simulate(seed, count, cases):
    rng = np.random.default_rng(seed)
    var = np.ones(BINS)
    var[0] += 1.2**2
    result = {case: [] for case in cases}
    for start in range(0, count, 128):
        n = min(count-start, 128)
        shape = (n, BINS, BINS, CHANNELS)
        noise = (rng.standard_normal(shape)+1j*rng.standard_normal(shape))*np.sqrt(var[None,None,:,None]/2)
        truth = rng.integers(CHANNELS, size=n)
        for case in cases:
            x = noise.copy()
            if case == "continuous":
                x[np.arange(n), :, :, truth] += np.sqrt(ENERGY)/BINS
            elif case in ("aligned", "opposite"):
                phase = 0 if case == "aligned" else BINS//2
                x[np.arange(n), :, phase, truth] += np.sqrt(ENERGY/BINS)
            elif case != "null":
                raise ValueError(case)
            power, found = scores(x, var)
            if case != "null":
                power[found != truth[:, None]] = 0
            result[case].append(power)
    return {case: np.vstack(chunks) for case, chunks in result.items()}


def experiment(count=TRIALS, seed=874311):
    train, check, test = np.random.SeedSequence(seed).spawn(3)
    calibration = simulate(train, count, ("null",))["null"]
    threshold = np.quantile(calibration, 0.99, axis=0)
    validation = simulate(check, count, ("null",))["null"]
    cases = simulate(test, count, ("aligned", "opposite", "continuous"))
    for case, values in {"null": validation, **cases}.items():
        detected = values > threshold
        base = detected[:, 0]
        for j, method in enumerate(METHODS):
            other = detected[:, j]
            yield (case, method, count, round(threshold[j], 5), other.sum(),
                   (other & ~base).sum(), (base & ~other).sum())


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "method", "trials", "threshold", "accepted", "only_method", "only_whole"))
    if "--combined" in sys.argv:
        writer.writerows(experiment(seed=874312))
    else:
        writer.writerows(row for row in experiment() if row[1] != "combined")
