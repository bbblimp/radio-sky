"""F59. Allow neighbouring clock orders to compete when pairing two visits."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.uncertain_search import (FINE, LENGTH, ORDERS, ROTATIONS, match, refined,
                                          soft, spectrum, winner)
from experiments.visit_search import BLOCKS, emit, quantise, signals, sources, streams

METHODS = ("four", "eight", "separate", "average")
CASES = ("pulse", "same", "small", "large", "uniform", "outside", "once", "reset")
HEADER = ("pair", "left", "right", "case", "block", "truth", "change",
          *(m+"_"+f for m in METHODS for f in ("score", "a", "b", "different")))


def change(pair, case):
    if case == "uniform":
        return np.random.default_rng([260592, pair]).uniform(-8, 8, BLOCKS)
    size = {"small": 2.125, "large": 6.375, "outside": 10.}.get(case, 0.)
    return size*(1-2*(np.arange(BLOCKS)//2 % 2))


def separate(p, q, base, step):
    """Search all pairs of refined frequencies under the final shift bound."""
    offsets = (ORDERS[:, None]*ROTATIONS+FINE).ravel()
    shifts = step[:, None, None]+offsets[None, None, :]-offsets[None, :, None]
    z = p.reshape(len(p), -1, 1) + q.reshape(len(q), 1, -1)
    z[abs(shifts) > 8] = -np.inf
    i, j = np.divmod(z.reshape(len(z), -1).argmax(axis=1), len(offsets))
    return np.column_stack((z[np.arange(len(z)), i, j], (base+offsets[i]) % LENGTH,
                            (base+step+offsets[j]) % LENGTH, i//len(FINE) != j//len(FINE)))


def search(x, y):
    a, b = spectrum(x, ROTATIONS), spectrum(y, ROTATIONS)
    peaks = []
    for bound in (4, 8):
        centre, step = match(a, b, bound)
        p = refined(x, centre, 0).max(axis=3)
        q = refined(y, centre+step, 0).max(axis=3)
        common = winner(p, q, centre, step, 0, moving=True, bound=bound)
        peaks.append(np.column_stack((common[:, :3], np.zeros(len(x)))))
    peaks.append(separate(p, q, centre, step))
    left = soft(refined(x, centre, 0, 128))
    right = soft(refined(y, centre+step, 0, 128))
    peaks.append(separate(left, right, centre, step))
    return np.column_stack(peaks)


def draws(i):
    return np.random.default_rng([260590, i]).uniform(900, 3200, BLOCKS)


def pair_rows(task):
    i, pair = task
    x, y = [s.restore(59000+2*i+j).reshape(BLOCKS, LENGTH)/np.sqrt(2) for j, s in enumerate(pair)]
    truth = draws(i)
    def wave(samples, j, freq, label):
        rng = np.random.default_rng([260591, i, j])
        return quantise(next(w for k, w in signals(samples, freq, rng, bool(j)) if k == label))
    out = []
    for name in CASES[:1] if i < 3 else CASES:
        step = change(i, name)
        label = {"once": "once", "reset": "reset_off48", "pulse": "pulse"}.get(name, "delayed")
        left, right = wave(x, 0, truth, label), wave(y, 1, truth+step, label)
        for start in range(0, BLOCKS, 8):
            for j, row in enumerate(search(left[start:start+8], right[start:start+8]), start):
                out.append((i, pair[0].key, pair[1].key, name, j, truth[j], step[j],
                            *(round(v, 10) for v in row)))
    return out


def run(jobs):
    bank = sorted(sources(), key=lambda s: s.jd)[:6]+streams()
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for result in pool.map(pair_rows, [(i, bank[2*i:2*i+2]) for i in range(6)]):
            yield from result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    emit(HEADER, run(parser.parse_args().jobs))
