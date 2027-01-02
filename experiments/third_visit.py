"""F64. Use a third spectrum to re-rank F59 candidate pairs without truth inputs."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.uncertain_search import (FINE, LENGTH, ORDERS, ROTATIONS, match, refined,
                                          soft, spectrum)
from experiments.visit_search import BLOCKS, GRID, emit, quantise, signals, sources, streams

METHODS = ("pair", "hold", "predict")
CASES = ("pulse", "stationary", "moving", "reverse", "missing", "slip", "slip_pulse")
FIELDS = ("score", "a", "b", "c", "support")
HEADER = ("triple", "first", "second", "third", "case", "block", "truth", "change",
          *(m+"_"+f for m in METHODS for f in FIELDS))


def forecast(a, b):
    """Time gap 1 followed by 1/2. Wrap the displacement before predicting."""
    step = (b-a+LENGTH/2) % LENGTH-LENGTH/2
    return (b+.5*step) % LENGTH


def rank(p, q, centre, step, third):
    """Enumerate the same offsets and tie order as orders.separate."""
    shifts = (ORDERS[:, None]*ROTATIONS+FINE).ravel()
    n = len(p)
    a = centre[:, None, None]+shifts[None, :, None]
    b = (centre+step)[:, None, None]+shifts[None, None, :]
    delta = step[:, None, None]+shifts[None, None, :]-shifts[None, :, None]
    grid = p.reshape(n, -1, 1)+q.reshape(n, 1, -1)
    grid[abs(delta) > 8] = -np.inf
    result = []
    rows = np.arange(n)
    for method in METHODS:
        c = b if method == "hold" else forecast(a, b)
        index = np.rint(c*4).astype(int) % GRID
        support = third[rows[:, None, None], index]
        score = grid if method == "pair" else grid+support
        i, j = np.divmod(score.reshape(n, -1).argmax(axis=1), len(shifts))
        at = rows, i, j
        # For "pair", record the blind prediction only after the pair wins.
        result.append(np.column_stack((score[at], a[rows, i, 0] % LENGTH, b[rows, 0, j] % LENGTH,
                                       np.broadcast_to(index, grid.shape)[at]/4,
                                       np.broadcast_to(support, grid.shape)[at])))
    return np.column_stack(result)


def search(x, y, z):
    centre, step = match(spectrum(x, ROTATIONS), spectrum(y, ROTATIONS), bound=8)
    p = soft(refined(x, centre, 0, 128))
    q = soft(refined(y, centre+step, 0, 128))
    return rank(p, q, centre, step, spectrum(z, ROTATIONS))


def cases(i, guard):
    if i < 2:
        return ("pulse", "missing") if guard else ("pulse",)
    return CASES+("independent",) if guard else CASES


def trajectory(i, case, guard=False):
    rng = np.random.default_rng([260650 if guard else 260640, i])
    a = rng.uniform(900, 3200, BLOCKS)
    d = rng.uniform(-8, 8, BLOCKS) if case != "stationary" else np.zeros(BLOCKS)
    if case == "independent":
        return a, d, a+d+rng.uniform(-8, 8, BLOCKS)
    return a, d, a+(0.5 if case == "reverse" else 1.5)*d


def triple_rows(task):
    i, triple, guard = task
    blocks = [s.restore((65000 if guard else 64000)+3*i+j).reshape(BLOCKS, LENGTH)/np.sqrt(2) for j, s in enumerate(triple)]
    output = []
    for case in cases(i, guard):
        a, d, c = trajectory(i, case, guard)
        visits = []
        for j, (x, freq) in enumerate(zip(blocks, (a, a+d, c))):
            label = "pulse" if case.endswith("pulse") or (j == 2 and case == "missing") else "delayed"
            rate = ROTATIONS
            if j == 2 and case.startswith("slip"):
                rate += ((1-2*(np.arange(BLOCKS) % 2))/8)[:, None]
            rng = np.random.default_rng([260651 if guard else 260641, i, j])
            wave = next(w for k, w in signals(x, freq, rng, bool(j), rate) if k == label)
            visits.append(quantise(wave))
        for start in range(0, BLOCKS, 8):
            values = search(*(v[start:start+8] for v in visits))
            for j, row in enumerate(values, start):
                output.append((i, *(s.key for s in triple), case, j, a[j], d[j],
                               *(round(v, 10) for v in row)))
    return output


def run(jobs, guard=False):
    bank = sorted(sources(), key=lambda s: s.jd)[:6]+streams()
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for rows in pool.map(triple_rows, [(i, bank[3*i:3*i+3], guard) for i in range(4)]):
            yield from rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--guard", action="store_true")
    emit(HEADER, run(**vars(parser.parse_args())))
