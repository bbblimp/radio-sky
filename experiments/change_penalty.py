"""F35. How much evidence should it take to report a frequency step?"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import sys

import numpy as np

from experiments.changing_signals import (GROUPS, LENGTH, N, cut, models, pair, recordings,
                                          restore, signs)

CASES = ("steady", "rate", "middle", "variable")
METHODS = ("fixed", "bounded", "penalty", "variable")
ROOT = Path("out/penalty")


def decide(scores):
    """Each choice has columns for score, initial bin, final bin and split time."""
    cumulative = np.cumsum(scores, axis=1)
    total = cumulative[:, -1]
    first = total.argmax(axis=1)
    fixed = np.column_stack((total.max(axis=1), first, first, np.zeros(len(total))))
    proposals = []
    for t in range(2, 7):
        left = cumulative[:, t-1]
        score, a, b = pair(left, total-left, "bounded")
        proposals.append(np.column_stack((score, a, b, t*(a != b))))

    def choose(options, penalty):
        best = fixed.copy()
        for option in options:
            score = option[:, 0] - penalty
            replace = (option[:, 3] != 0) & (score > best[:, 0])
            best[replace] = option[replace]
            best[replace, 0] = score[replace]
        return best

    middle = proposals[2:3]
    return np.stack([fixed, choose(middle, 0), choose(middle, np.log(8)),
                     choose(proposals, np.log(40))], axis=1)


def detect(packed):
    x = (packed[..., 0]+1j*packed[..., 1]).reshape(-1, N)/np.sqrt(2)
    return np.vstack([decide(models(x[i:i+256])[2].reshape(-1, LENGTH, N))
                      for i in range(0, len(x), 256)])


def generate(job):
    i, (key, data) = job
    x = restore(data, 35000+i)
    rng = np.random.default_rng([260350, i])
    start = rng.integers(80, 176, GROUPS)
    p, q = rng.uniform(0, 2*np.pi, (2, GROUPS))
    before, after = rng.uniform(2.4, 4.1, (2, GROUPS))
    where = rng.integers(2, 7, GROUPS)
    jump = rng.choice([-1, 1], GROUPS)*rng.integers(1, 5, GROUPS)
    t = np.arange(N*LENGTH)/N
    np.savez(ROOT/f"{key}-original.npz", values=detect(signs(x)))
    if i < 5:
        return
    for case in CASES:
        step = jump if case in ("middle", "variable") else np.zeros_like(jump)
        when = np.full(GROUPS, 4) if case == "middle" else where
        elapsed = np.maximum(0, t-when[:, None])
        cycles = start[:, None]*t + step[:, None]*elapsed
        mod = before[:, None]*t
        if case != "steady":
            mod += (after-before)[:, None]*elapsed
        phase = 2*np.pi*cycles+p[:, None]+2*np.sin(2*np.pi*mod+q[:, None])
        y = np.exp(1j*phase)*np.sqrt(64/(N*LENGTH))
        np.savez(ROOT/f"{key}-{case}.npz", values=detect(signs(x+y)), start=start,
                 end=start+step, when=when*(step != 0))


def blank(key):
    with np.load(ROOT/f"{key}-original.npz") as f:
        return f["values"]


def thresholds(keys, count):
    return cut(np.vstack([blank(k)[:, :, 0] for k in keys]), count)


def study(label, keys, cuts):
    for key in keys:
        control = blank(key)
        for case in ("original", *CASES):
            with np.load(ROOT/f"{key}-{case}.npz") as data:
                scores = data["values"]
                active = scores[:, :, 0] > cuts
                step = active & (scores[:, :, 3] != 0)
                if case != "original":
                    def hits(matrix):
                        return ((matrix[:, :, 0] > cuts) & (matrix[:, :, 1] == data["start"][:, None])
                                & (matrix[:, :, 2] == data["end"][:, None]))
                    match, absent = hits(scores), hits(control)
                    clean = match & ~absent
                    timed = clean & (scores[:, :, 3] == data["when"][:, None])
                for i, method in enumerate(METHODS):
                    counts = [""]*9
                    if case != "original":
                        counts = [m[:, i].sum() for m in (match, absent, match & absent, clean, timed)]
                        for ref in (1, 2):
                            counts.extend([(clean[:, i] & ~clean[:, ref]).sum(),
                                           (~clean[:, i] & clean[:, ref]).sum()])
                    yield (label, key, case, method, GROUPS, cuts[i], active[:, i].sum(),
                           step[:, i].sum(), *counts)


def run(jobs):
    streams = list(enumerate(recordings()))
    train, test, ref = ([k for i, (k, _) in part] for part in
                        (streams[:5], streams[5:-1], streams[-1:]))
    if jobs:
        ROOT.mkdir(exist_ok=True, parents=True)
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(generate, streams[:5]))
            np.savetxt(ROOT/"cuts.txt", thresholds(train, 40))
            list(pool.map(generate, streams[5:]))
    frozen = np.loadtxt(ROOT/"cuts.txt")
    if not np.array_equal(frozen, thresholds(train, 40)):
        raise ValueError("Calibration changed")
    yield from study("frozen", test, frozen)
    yield from study("equal", test, thresholds(test, 112))
    yield from study("reference", ref, frozen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=0, help="Generate new scores before reporting")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("sample", "source", "case", "method", "n", "cut", "alerts", "steps",
                  "tracks", "absent", "both", "positive_only", "timed", "gain_bounded", "loss_bounded",
                  "gain_penalty", "loss_penalty"))
    out.writerows(run(parser.parse_args().jobs))
