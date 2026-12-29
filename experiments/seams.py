"""Matched-duration tone search over adjacent windows, with paired noise trials."""

import csv
import sys
import numpy as np

FS = 16
WINDOW = 1718  # nearest whole sample to 107.37 seconds
OVERLAP = 20 * FS
STRIDE = WINDOW - OVERLAP
SEED = 190740
ENERGY = 14.0
TRIALS = 50000
ALPHA = 0.01


def slices(start, length):
    """Intersections in event coordinates for a start within one stride."""
    if not (0 <= start < STRIDE and 0 < length <= STRIDE):
        raise ValueError("Require one stride or less")
    # Consider the previous window too when the event begins in an overlap.
    return [slice(max(0, edge-start), min(length, edge+WINDOW-start))
            for edge in (-STRIDE, 0, STRIDE)
            if edge < start+length and edge+WINDOW > start]


def peak(samples, bins):
    # Keep a common frequency grid. Unit noise variance per complex sample.
    power = np.abs(np.fft.fft(samples, n=bins, axis=-1))**2 / samples.shape[-1]
    return power.max(axis=-1), power.argmax(axis=-1)


def scores(x, intervals):
    n = x.shape[-1]
    full, fbin = peak(x, n)
    single, sbin = np.zeros(len(x)), np.zeros(len(x), dtype=int)
    for sl in intervals:
        score, index = peak(x[:, sl], n)
        update = score > single
        single[update], sbin[update] = score[update], index[update]
    return np.column_stack((single, full)), np.column_stack((sbin, fbin))


def trials(duration, before_end, count=TRIALS):
    n = duration * FS
    windows = slices(WINDOW - before_end*FS, n)
    streams = np.random.SeedSequence(SEED).spawn(3)
    outputs = []
    # Independent calibration, validation and injection. Reuse trial noise across
    # positions of the same duration and across the two methods for paired tests.
    for role, seed in enumerate(streams):
        rng = np.random.default_rng(seed)
        chunks = []
        for j in range(0, count, 200):
            shape = (min(200, count-j), n)
            x = (rng.standard_normal(shape) + 1j*rng.standard_normal(shape)) / np.sqrt(2)
            if role == 2:
                # A fixed on-grid tone. FFT searches all bins within the known gate.
                x += np.sqrt(ENERGY/n) * np.exp(2j*np.pi*np.arange(n)/8)
            score, index = scores(x, windows)
            if role == 2:
                score[index != n//8] = 0  # A wrong winning frequency is a miss.
            chunks.append(score)
        outputs.append(np.concatenate(chunks))
    cal, validation, injection = outputs
    thresholds = np.quantile(cal, 1-ALPHA, axis=0)
    return (validation > thresholds).mean(axis=0), (injection > thresholds).mean(axis=0)


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("duration_s", "start_before_end_s", "best_window_s",
                     "single_false", "joined_false", "single_recovery", "joined_recovery"))
    for duration, before_end in ((13, 40), (60, 70), (60, 50), (60, 40)):
        intervals = slices(WINDOW-before_end*FS, duration*FS)
        longest = max(i.stop-i.start for i in intervals)
        false, recovered = trials(duration, before_end)
        writer.writerow((duration, before_end, longest/FS, *false, *recovered))


if __name__ == "__main__":
    main()
