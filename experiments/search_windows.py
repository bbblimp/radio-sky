"""Search for a burst with unknown frequency, onset and duration across a boundary."""

import csv
import sys

import numpy as np

from experiments.seams import ALPHA, ENERGY, FS, STRIDE, WINDOW, peak

STARTS = tuple(range(10, 81, 10))  # seconds before the first window ends
DURATIONS = (30, 60)
GRID = [(start, length) for start in STARTS for length in DURATIONS]
SAMPLES = WINDOW + STRIDE
TRIALS = 50000
INJECTIONS = 5000


def gates(start, length):
    """Two window intersections and the full burst, in continuous sample indices."""
    lo = WINDOW - start*FS
    hi = lo + length*FS
    whole = slice(lo, hi)
    pieces = [slice(max(lo, left), min(hi, left+WINDOW))
              for left in (0, STRIDE) if lo < left+WINDOW and hi > left]
    return pieces, whole


def search(x):
    """Largest normalised power over times, durations and all Fourier bins."""
    score = np.full((len(x), 2), -np.inf)
    frequency = np.zeros_like(score)
    onset = np.zeros_like(score)
    for start, length in GRID:
        pieces, whole = gates(start, length)
        power, bins = peak(x[:, whole], length*FS)

        def update(method, power, bins):
            improved = power > score[:, method]
            score[improved, method] = power[improved]
            frequency[improved, method] = bins[improved] / length
            onset[improved, method] = start

        update(1, power, bins)
        for sl in pieces:
            if sl == whole:
                update(0, power, bins)
            else:
                update(0, *peak(x[:, sl], length*FS))
    return score, frequency, onset


def simulate(seed, count, event=None):
    rng = np.random.default_rng(seed)
    chunks = []
    for i in range(0, count, 128):
        shape = (min(128, count-i), SAMPLES)
        x = (rng.standard_normal(shape) + 1j*rng.standard_normal(shape)) / np.sqrt(2)
        if event is not None:
            start, length = event
            _, whole = gates(start, length)
            n = length*FS
            x[:, whole] += np.sqrt(ENERGY/n) * np.exp(2j*np.pi*np.arange(n)/8)
        chunks.append(search(x))
    return tuple(np.concatenate(column) for column in zip(*chunks))


def main():
    seeds = np.random.SeedSequence(308175).spawn(2+len(GRID))
    calibration, _, _ = simulate(seeds[0], TRIALS)
    threshold = np.quantile(calibration, 1-ALPHA, axis=0)
    validation, _, _ = simulate(seeds[1], TRIALS)
    false = (validation > threshold).mean(axis=0)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("duration_s", "start_before_end_s", "injections",
                     "separate_threshold", "joined_threshold", "separate_false", "joined_false",
                     "separate_frequency", "joined_frequency", "separate_localised", "joined_localised",
                     "localised_separate_only", "localised_joined_only"))
    for seed, event in zip(seeds[2:], GRID):
        start, length = event
        score, frequency, onset = simulate(seed, INJECTIONS, event)
        recovered = (score > threshold) & (frequency == FS/8)
        local = recovered & (abs(onset-start) <= 10)
        exclusive = (local & ~local[:, ::-1]).sum(axis=0)
        writer.writerow((length, start, INJECTIONS, *threshold.round(6), *false,
                         *recovered.mean(axis=0), *local.mean(axis=0), *exclusive))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
