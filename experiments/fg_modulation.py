"""F16. Paired modulation search on non-overlapping Arecibo sign blocks."""

import csv
import sys

import numpy as np

from experiments.fg_trials import KEYS, sources
from experiments.inject import unpack
from experiments.modulation import CASES, N, TIME, search, waveform

METHODS = ("fft", "expanded", "weighted")
SEED = 160163
HALF = np.exp(-1j*np.pi*TIME)


def quantise(x):
    return (np.where(x.real >= 0, 1., -1.) + 1j*np.where(x.imag >= 0, 1., -1.))/np.sqrt(2)


def score(samples):
    power, centres = search(samples)
    half, shifted = search(samples*HALF)
    choices = np.column_stack((power[:, 0], power[:, 1]-np.log(14),
                               half[:, 0], half[:, 1]-np.log(14)))
    frequencies = np.column_stack((centres, shifted+0.5))
    index = (np.arange(len(choices)), choices.argmax(axis=1))
    return (np.column_stack((power, choices[index])),
            np.column_stack((centres, frequencies[index])))


def evaluate(source, calibration):
    """Return score and winning frequency per block. All cases share one input."""
    i = KEYS.index(source.key)
    x = source.restore(16000+i).reshape(-1, N)/np.sqrt(2)
    control = quantise(x)
    if not np.array_equal(control.ravel(), unpack(source.payload, x.size)/np.sqrt(2)):
        raise ValueError(f"Background sign mismatch in {source.key}")
    rng = np.random.default_rng([SEED, i])
    truth = rng.integers(80, 176, size=len(x))
    phase = rng.uniform(0, 2*np.pi, (len(x), 4))
    cases = ("original",) if calibration else ("original", *CASES)
    result = {case: [] for case in cases}
    for first in range(0, len(x), 256):
        s = slice(first, first+256)
        for case in cases:
            y = control[s] if case == "original" else quantise(x[s]+waveform(case, truth[s], phase[s]))
            result[case].append(score(y))
    return truth[:, None], {case: tuple(np.vstack(a) for a in zip(*values))
                            for case, values in result.items()}


def changes(outcome):
    return (outcome.sum(axis=0), (outcome & ~outcome[:, :1]).sum(axis=0),
            (~outcome & outcome[:, :1]).sum(axis=0))


def results(source, threshold):
    truth, values = evaluate(source, False)
    null, control = values["original"]
    for case, (power, winner) in values.items():
        alarm = power > threshold
        expected = truth + (0.4 if case == "offgrid" else 0)
        located = alarm & (abs(winner-expected) <= 0.5)
        absent = (null > threshold) & (abs(control-expected) <= 0.5)
        fields = (*changes(alarm), *changes(located), absent.sum(axis=0),
                  (located & absent).sum(axis=0))
        for i, method in enumerate(METHODS):
            counts = [int(f[i]) for f in fields]
            if case == "original":
                counts[3:] = [""]*5
            yield (source.key, case, method, len(alarm), round(threshold[i], 8), *counts)


def experiment():
    streams = sorted(sources(), key=lambda s: s.jd)
    calibration = [evaluate(s, True)[1]["original"][0] for s in streams[:5]]
    threshold = np.quantile(np.vstack(calibration), 0.99, axis=0)
    for source in streams[5:]:
        yield from results(source, threshold)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "case", "method", "trials", "threshold", "alarms", "gained_alarms",
                     "lost_alarms", "centres", "gained_centres", "lost_centres", "absent", "both"))
    writer.writerows(experiment())
