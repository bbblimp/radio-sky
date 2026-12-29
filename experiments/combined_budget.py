"""F29. Preserve separate reporting slots for matched, unfamiliar and short signals."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import sys

import numpy as np

from experiments.persistence import (CASES, GROUPS, METHODS, ROOT, calibrate, cut, recordings,
                                     restore, search, signal, signs)
from experiments.persistence_scores import selection

BRANCHES = ("plain_sum", "fixed_sum", "wide_sum", "fixed_peak")
INDICES = [METHODS.index(k) for k in BRANCHES]
DURATIONS = (1, 2, 4, 8)


def generate(job):
    index, (key, payload) = job
    x = restore(payload, 29000+index)
    rng = np.random.default_rng([260290, index])
    bins = rng.integers(80, 176, GROUPS) + rng.uniform(-.5, .5, GROUPS)
    phases = rng.uniform(0, 2*np.pi, (GROUPS, 4))
    rate = rng.uniform(2.4, 4.1, GROUPS)
    gap = rng.uniform(10.5, 19.5, GROUPS)
    for duration in DURATIONS:
        starts = rng.integers(0, 9-duration, GROUPS)
        y = signal("burst", bins, phases, rate, gap, starts, duration)
        p, k = search(signs(x+y))
        np.savez(ROOT/f"{key}-duration{duration}.npz", scores=p, bins=k, truth=bins)


def thresholds(names, budget):
    scores = []
    for key in names:
        with np.load(ROOT/f"{key}-original.npz") as ref:
            scores.append(ref["scores"][:, INDICES])
    return calibrate(names, budget), cut(np.vstack(scores), budget//4)


def four(scores, bins, cuts):
    reported = np.where(scores[:, INDICES] > cuts, bins[:, INDICES], -1)
    for j in range(1, len(INDICES)):
        duplicate = (reported[:, :j] == reported[:, j:j+1]).any(axis=1)
        reported[duplicate, j] = -1
    return reported


def reports(key, case, cuts, extra):
    with np.load(ROOT/f"{key}-{case}.npz") as ref:
        p, k = ref["scores"], ref["bins"]
        selected = selection(p, k, cuts)
        out = {name: selected[:, i] for name, i in zip(BRANCHES, INDICES)}
        out["split_sum"] = selected[:, -1]
        out["four"] = four(p, k, extra)
        return out, None if case == "original" else ref["truth"]


def study(names):
    train, test, ref = names[:5], names[5:-1], names[-1:]
    frozen = thresholds(train, 40)
    if not np.array_equal(frozen[0], np.loadtxt(ROOT/"frozen.txt")):
        raise ValueError("Frozen thresholds changed")
    for label, keys, levels in (("frozen", test, frozen), ("equal", test, thresholds(test, 112)),
                                ("reference", ref, frozen)):
        blanks = {k: reports(k, "original", *levels)[0] for k in keys}
        for case in (*CASES, *(f"duration{d}" for d in DURATIONS)):
            arms, truth = zip(*(reports(k, case, *levels) for k in keys))
            target = np.concatenate(truth)[:, None]
            metrics = {}
            for name in arms[0]:
                absent = np.vstack([blanks[k][name] for k in keys])
                present = np.vstack([a[name] for a in arms])
                match = (abs(present-target) <= .5).any(axis=1)
                blank = (abs(absent-target) <= .5).any(axis=1)
                metrics[name] = ((absent >= 0).sum(), (present >= 0).sum(), blank.sum(),
                                 (blank & match).sum(), match & ~blank)
            new = metrics["four"][-1]
            for name, (load, candidates, absent, both, hit) in metrics.items():
                yield (label, case, name, len(hit), load, candidates, absent, both, hit.sum(),
                       (new & ~hit).sum(), (hit & ~new).sum())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--generate", action="store_true")
    args = parser.parse_args()
    streams = recordings()
    if args.generate:
        with ProcessPoolExecutor(max_workers=4) as pool:
            list(pool.map(generate, list(enumerate(streams))[5:]))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("set", "case", "method", "n", "control_load", "candidates", "absent",
                     "both", "positive_only", "gain_to_four", "loss_to_four"))
    writer.writerows(study([key for key, _ in streams]))
