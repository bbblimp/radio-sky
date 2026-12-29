"""Validate and score joint clock orders at bounded frequency changes."""

from collections import defaultdict

import numpy as np

from experiments.older_inputs import KEYS
from experiments.orders import BLOCKS, CASES, LENGTH, METHODS, ROTATIONS, change, draws
from experiments.refinement_scores import RESULTS, emit, read
from experiments.uncertain_scores import GROUPS, locate, threshold

HEADER = ("mode", "case", "method", "pair", "cut", "n", "alerts", "first", "joint",
          "one_offset", "different", "joint_different", "absent_first", "absent_joint")


def parse(rows):
    fg = sorted(read(RESULTS/"fg-sources.csv"), key=lambda r: float(r["jd"]))[:6]
    names = [r["source"] for r in fg]+list(KEYS)
    it = iter(rows)
    data = defaultdict(list)
    for i in range(6):
        truth = draws(i)
        split = "train" if i < 3 else "test"
        for case in CASES[:1] if split == "train" else CASES:
            delta = change(i, case)
            for j in range(BLOCKS):
                r = next(it, None)
                if (not r or (int(r["pair"]), r["left"], r["right"], r["case"], int(r["block"]),
                              float(r["truth"]), float(r["change"])) !=
                        (i, *names[i*2:i*2+2], case, j, truth[j], delta[j])):
                    raise ValueError("Unmatched frequency trials")
                for method in METHODS:
                    data[split, case, method].append([float(r[method+"_"+k])
                                                     for k in ("score", "a", "b", "different")])
    if next(it, None):
        raise ValueError("Extra blocks")
    results = {}
    for key, values in data.items():
        split, case, m = key
        x = np.array(values).T
        step = (x[2]-x[1]+LENGTH/2) % LENGTH-LENGTH/2
        different = abs(np.rint(step*4)-step*4) > 1e-8
        if (not np.isfinite(x).all() or (x[0] <= 0).any() or (x[1:3] < 0).any()
                or (x[1:3] >= LENGTH).any() or (abs(step) > (4 if m == "four" else 8)+1e-8).any()
                or (m in ("four", "eight") and different.any()) or (x[3] != different).any()):
            raise ValueError(f"Invalid paired frequency or order {key}")
        results[key] = x
        if m == "separate" and (x[0] < results[split, case, "eight"][0]).any():
            raise ValueError("Lost a common-order trial")
    return results


def study(data):
    a = np.concatenate([draws(i) for i in range(3, 6)])
    for mode in ("frozen", "equal"):
        for case in CASES:
            b = a+np.concatenate([change(i, case) for i in range(3, 6)])
            for m in METHODS:
                x = data["test", case, m]
                ctrl = data["test", "pulse", m]
                cut = threshold(data["train", "pulse", m] if mode == "frozen" else ctrl)
                live = x[0] > cut
                metrics = {"different": live & (x[3] == 1)}
                if case != "pulse":
                    metrics["absent_first"] = locate(ctrl, cut, a)
                    metrics["first"] = locate(x, cut, a) & ~metrics["absent_first"]
                    if case != "once":
                        metrics["absent_joint"] = locate(ctrl, cut, a, b)
                        metrics["joint"] = locate(x, cut, a, b) & ~metrics["absent_joint"]
                        metrics["joint_different"] = metrics["joint"] & metrics["different"]
                        left, right = abs(x[1]-a), abs(x[2]-b)
                        metrics["one_offset"] = live & (((left <= .5) & (abs(right-ROTATIONS) <= .5)) |
                                                        ((right <= .5) & (abs(left-ROTATIONS) <= .5)))
                yield (mode, case, m), (cut, live, metrics)


def results():
    return dict(study(parse(read(RESULTS/"order-scores.csv"))))


def summary(data):
    for key, (cut, live, metrics) in data.items():
        for pair, part in GROUPS.items():
            counts = [int(metrics[k][part].sum()) if k in metrics else "" for k in HEADER[7:]]
            yield *key, pair, cut, len(live[part]), int(live[part].sum()), *counts


def comparisons(data):
    for (mode, case, method), (_, _, metrics) in data.items():
        if method == "four" or case == "pulse":
            continue
        refs = {"eight": ("four",), "separate": ("eight",), "average": ("separate", "four")}
        for ref in refs[method]:
            for point in ("first", "joint") if case != "once" else ("first",):
                earlier = data[mode, case, ref][2]
                yield (f"{mode} {case} {point} {ref} vs {method}", 3*BLOCKS,
                       set(np.flatnonzero(earlier[point])), set(np.flatnonzero(metrics[point])))


if __name__ == "__main__":
    emit(HEADER, summary(results()))
