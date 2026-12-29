"""F34. Test rate changes and discrete frequency changes with blind endpoint estimates."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import sys

import numpy as np

from experiments.dual_search import signs
from experiments.persistence import GROUPS, LENGTH, N, cut, models, recordings, restore

ROOT = Path("out/changes")
# Step time, maximum signed displacement, phase modulation law.
CASES = {
    "tone": (4, 0, "none"), "fm": (4, 0, "steady"),
    "rate": (4, 0, "switch"), "ramp": (4, 0, "ramp"),
    "step": (4, 4, "steady"), "both": (4, 4, "switch"),
    "early": (2, 4, "steady"), "late": (6, 4, "steady"), "far": (4, 7, "steady"),
}
METHODS = ("fixed", "bounded", "free")
BANKS = ("fft", "wide")


def waveform(case, centre, direction, phases):
    """Integrate piecewise frequency laws in cycles, preserving phase at a change."""
    when, delta, law = CASES[case]
    t = np.arange(N*LENGTH)/N
    shift = delta*direction
    cycles = centre[:, None]*t + shift[:, None]*np.maximum(0, t-when)
    phase = 2*np.pi*cycles + phases[:, :1]
    if law != "none":
        mod = 3*t
        if law == "switch":
            mod = mod + .5*np.maximum(0, t-when)
        elif law == "ramp":
            mod = 2.5*t + .75*t**2/LENGTH
        phase += 2*np.sin(2*np.pi*mod + phases[:, 1:2])
    return np.exp(1j*phase)*np.sqrt(64/(N*LENGTH)), centre + shift


def pair(left, right, method):
    """Maximise the joint score. Disallow wraparound between ends of the band."""
    row = np.arange(len(left))
    if method == "fixed":
        a = b = (left+right).argmax(axis=1)
    elif method == "free":
        a, b = left.argmax(axis=1), right.argmax(axis=1)
    elif method == "bounded":
        padded = np.pad(right, ((0, 0), (4, 4)), constant_values=-np.inf)
        choices = np.lib.stride_tricks.sliding_window_view(padded, 9, axis=1)
        a = (left + choices.max(axis=2)).argmax(axis=1)
        b = a + choices[row, a].argmax(axis=1) - 4
    else:
        raise ValueError(method)
    return left[row, a]+right[row, b], a, b


def detect(packed):
    x = (packed[..., 0]+1j*packed[..., 1]).reshape(-1, N)/np.sqrt(2)
    batches = []
    for j in range(0, len(x), 256):
        plain, _, wide = models(x[j:j+256])
        group = []
        for data in (plain, wide):
            left, right = data.reshape(-1, 2, LENGTH//2, N).sum(axis=2).transpose(1, 0, 2)
            group.extend(pair(left, right, m) for m in METHODS)
        batches.append(np.asarray(group))
    # One result per group, bank and endpoint rule.
    scores, a, b = np.concatenate(batches, axis=-1).transpose(1, 2, 0)
    return scores, a.astype(int), b.astype(int)


def generate(job):
    index, (key, payload) = job
    x = restore(payload, 34000+index)
    rng = np.random.default_rng([260340, index])
    centre = rng.integers(80, 176, GROUPS)
    phases = rng.uniform(0, 2*np.pi, (GROUPS, 2))
    direction = rng.choice([-1, 1], GROUPS)
    for case in (("original",) if index < 5 else ("original", *CASES)):
        if case == "original":
            samples, end = x, centre
        else:
            injection, end = waveform(case, centre, direction, phases)
            samples = x+injection
        scores, start_bin, end_bin = detect(signs(samples))
        np.savez(ROOT/f"{key}-{case}.npz", scores=scores, a=start_bin, b=end_bin,
                 start=centre, end=end)
    return key


def thresholds(keys, budget):
    scores = []
    for k in keys:
        with np.load(ROOT/f"{k}-original.npz") as row:
            scores.append(row["scores"])
    return cut(np.vstack(scores), budget)


def measures(row, control, cuts):
    first, last = row["start"][:, None], row["end"][:, None]
    def matched(d):
        accepted = d["scores"] > cuts
        initial = accepted & (d["a"] == first)
        return accepted, initial, initial & (d["b"] == last)
    alerts, initial, track = matched(row)
    _, first0, track0 = matched(control)
    stepped = alerts & (row["a"] != row["b"])
    clean = track & ~track0
    for i in range(6):
        values = [x[:, i].sum() for x in (alerts, stepped, initial & ~first0, track,
                                           track0, track & track0, clean)]
        for j in (i//3*3, i//3*3+2, i%3):
            values.extend([(clean[:, i] & ~clean[:, j]).sum(), (~clean[:, i] & clean[:, j]).sum()])
        yield values


def study(label, keys, cuts):
    for key in keys:
        with np.load(ROOT/f"{key}-original.npz") as control:
            for case in (("original",) if label == "train" else ("original", *CASES)):
                with np.load(ROOT/f"{key}-{case}.npz") as row:
                    for i, stats in enumerate(measures(row, control, cuts)):
                        if case == "original":
                            stats[2:] = [""]*11
                        yield (label, key, case, BANKS[i//3], METHODS[i%3], GROUPS, cuts[i], *stats)


def run(jobs):
    streams = list(enumerate(recordings()))
    train, test, ref = ([s[0] for _, s in part] for part in
                        (streams[:5], streams[5:-1], streams[-1:]))
    if jobs:
        ROOT.mkdir(exist_ok=True, parents=True)
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            list(pool.map(generate, streams[:5]))
            np.savetxt(ROOT/"frozen.txt", thresholds(train, 40))
            list(pool.map(generate, streams[5:]))
    frozen = np.loadtxt(ROOT/"frozen.txt")
    if not np.array_equal(frozen, thresholds(train, 40)):
        raise ValueError("Calibration has changed")
    yield from study("train", train, frozen)
    yield from study("frozen", test, frozen)
    yield from study("equal", test, thresholds(test, 112))
    yield from study("reference", ref, frozen)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=0, help="Regenerate fixtures with this many workers")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("sample", "source", "case", "bank", "method", "n", "cut", "alerts", "steps",
                  "initial_only_test", "tracks", "absent", "both", "positive_only", "gained_fixed",
                  "lost_fixed", "gained_free", "lost_free", "gained_fft", "lost_fft"))
    out.writerows(run(parser.parse_args().jobs))
