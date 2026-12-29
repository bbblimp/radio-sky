"""F53. Revisit one clock peak with overlapping phase windows and clock offsets."""

import argparse
from functools import lru_cache

import numpy as np

from experiments.refinement_scores import RESULTS, emit, read
from experiments.visit_scores import HEADER, parse, report
from experiments.visit_search import GATES, LENGTH, PHASE_CASES, ROTATIONS, peak, run, spectra

METHODS = ("joint", "offsets", "phase", "both")
STARTS = 32
SHIFTS = np.array([k*ROTATIONS+d for k in (0, -1, 1, -2, 2, -3, 3, -4, 4)
                   for d in (0., -.25, .25)])


@lru_cache(maxsize=1)
def layout():
    time = np.arange(LENGTH)/LENGTH
    phase = (time*ROTATIONS % 1 * STARTS).astype(int)
    order = phase.argsort()
    count = np.bincount(phase, minlength=STARTS)
    starts = np.cumsum(count)-count
    rotations = np.exp(-2j*np.pi*SHIFTS[:, None]*time[order])
    return time[order], order, count, starts, rotations


def windows(z):
    """Sum four successive phase slices, including windows that wrap."""
    return sum(np.roll(z, -j, axis=-1) for j in range(STARTS//GATES))


def local_scores(x, centres):
    time, order, count, starts, rotations = layout()
    base = x[:, order]*np.exp(-2j*np.pi*centres[:, None]*time)
    slices = np.add.reduceat(base[:, None, :]*rotations, starts, axis=-1)
    power = abs(windows(slices))**2/windows(count)
    return power[:, :, ::STARTS//GATES].max(axis=2), power.max(axis=2)


def search(x, y):
    initial = spectra(x, ROTATIONS)[0] + spectra(y, ROTATIONS)[0]
    score, centres = peak(initial)
    a, b = local_scores(x, centres)
    c, d = local_scores(y, centres)
    offsets, fine = a+c, b+d
    np.testing.assert_allclose(offsets[:, 0], score, rtol=1e-10)
    # Preserve the original FFT evaluation of the common trial exactly.
    offsets[:, 0] = score
    fine[:, 0] = np.maximum(fine[:, 0], score)
    result = [score, centres]
    for z in (offsets, fine[:, :3], fine):
        k = z.argmax(axis=1)
        result.extend((z[np.arange(len(z)), k], (centres+SHIFTS[k]) % LENGTH))
    return np.column_stack(result)


def checked(rows):
    data = parse(rows, 530, PHASE_CASES, METHODS)
    for _, scores, bins in data.values():
        if ((scores[:, 1:] < scores[:, :1]).any() or
                (scores[:, 3:] < scores[:, 1:3]).any() or (bins[:, 0]*4 % 1 != 0).any()):
            raise ValueError("Invalid phase refinement")
        for j in (1, 2, 3):
            shifts = SHIFTS[:3] if j == 2 else SHIFTS
            delta = (bins[:, j:j+1]-bins[:, :1]-shifts+LENGTH/2) % LENGTH-LENGTH/2
            if (abs(delta).min(axis=1) > 1e-8).any():
                raise ValueError("Unexpected clock offset")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.summary:
        emit(HEADER, report(checked(read(RESULTS/"phase-scores.csv")), PHASE_CASES, METHODS))
    else:
        emit(("split", "a", "b", "block", "case", "truth",
              *(name+"_"+k for name in METHODS for k in ("score", "bin"))),
             run(args.jobs, 530, PHASE_CASES, search))
