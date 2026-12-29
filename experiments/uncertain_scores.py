"""F55–57. Verify the clock grid and score first-visit and joint localisations."""

from itertools import product

import numpy as np

from experiments.older_inputs import KEYS
from experiments.refinement_scores import RESULTS, emit, read
from experiments.uncertain_inputs import (BLOCKS, CONDITIONS, CONTROL, DENSE, ERRORS, INJECTED,
                                          TRAIN, draws, offsets)
from experiments.uncertain_search import CLOCKS, FIELDS, LENGTH, METHODS, ROTATIONS

HEADER = ("mode", "case", "method", "endpoint", "pair", "cut", "n", "alerts", "positive",
          "absent", "offset", "minus1", "plus1", "clock_near", "high_alerts", "high_positive")
GROUPS = {"all": slice(None), **{f"{KEYS[2*i]}+{KEYS[2*i+1]}": slice(i*BLOCKS, (i+1)*BLOCKS)
                                 for i in range(3)}}


def methods(name):
    return METHODS if name in DENSE else METHODS[:-2]


def parse(rows):
    fg = sorted(read(RESULTS/"fg-sources.csv"), key=lambda r: float(r["jd"]))[:6]
    streams = [r["source"] for r in fg]+list(KEYS)
    it = iter(rows)
    data = {}
    for i in range(6):
        split = "train" if i < 3 else "test"
        truth = draws(i)
        for name in TRAIN if i < 3 else CONDITIONS:
            error, shift = offsets(name)
            for j in range(BLOCKS):
                r = next(it, None)
                if (not r or (r["split"], r["left"], r["right"], r["case"], int(r["block"]),
                              float(r["truth"]), int(r["cycles32"]), int(r["shift8"])) !=
                        (split, *streams[i*2:i*2+2], name, j, truth[j], error[j], shift[j])):
                    raise ValueError(f"Missing or changed block {i} {name} {j}")
                for m in METHODS:
                    fields = [r[m+"_"+k] for k in FIELDS]
                    if m not in methods(name):
                        if any(fields):
                            raise ValueError("Unexpected dense trial")
                        continue
                    if (m == "first") != (fields[2] == ""):
                        raise ValueError("Wrong number of visits")
                    values = tuple(float(v) for v in fields if v)
                    if m == "first":
                        values = (values[0], values[1], values[1], *values[2:])
                    data.setdefault((split, name, m), []).append(values)
    if next(it, None):
        raise ValueError("Extra blocks")
    result = {}
    for key, rows in data.items():
        split, name, m = key
        x = np.array(rows)
        score, a, b, clock, gap = x.T
        delta = (b-a+LENGTH/2) % LENGTH-LENGTH/2
        if (not np.isfinite(x).all() or (score <= 0).any() or (gap < 0).any() or
                (gap > score).any() or (x[:, 1:3] < 0).any() or (x[:, 1:3] >= LENGTH).any()
                or not np.isin(clock, CLOCKS if m in ("bank", "both") else (0,)).all()
                or (abs(delta) > (4 if m in ("move", "both") else 0)+1e-8).any()
                or (abs(delta*4-np.rint(delta*4)) > 1e-8).any()):
            raise ValueError(f"Invalid clock peak {key}")
        result[key] = x.T
    for (split, name, m), x in result.items():
        if m in ("bank", "both"):
            base = "tied" if m == "bank" else "move"
            if (x[0] < result[split, name, base][0]).any():
                raise ValueError("Lost nominal search")
    return result


def locate(peak, cut, a, b=None):
    ok = (peak[0] > cut) & (abs(peak[1]-a) <= .5)
    if b is not None:
        ok &= abs(peak[2]-b) <= .5
    return ok


def threshold(background):
    scores = background[0]
    cut = np.sort(scores)[-7]
    if len(scores) != 3*BLOCKS or (scores > cut).sum() != 6:
        raise ValueError("Incomplete or tied calibration")
    return cut


def study(data):
    truth = np.concatenate([draws(i) for i in range(3, 6)])
    for mode, name in product(("frozen", "equal"), CONDITIONS):
        k, _ = CONDITIONS[name]
        error, shift = (np.tile(x, 3) for x in offsets(name))
        control = f"pulse{k}"
        for m in methods(name):
            x = data["test", name, m]
            bg = data["test", control, m]
            cut = threshold(data["train", "pulse0", m] if mode == "frozen" else bg)
            live = x[0] > cut
            if name in CONTROL:
                yield (mode, name, m, "control"), (cut, live, {})
                continue
            # Offset labels describe the first visit. The joint endpoint needs both frequencies.
            rate = ROTATIONS+error/32
            difference = x[1]-truth
            order = np.rint(difference/rate)
            displaced = live & (abs(order) >= 1) & (abs(order) <= 4) & (abs(difference-order*rate) <= .5)
            high = live & (x[4] >= 3)
            near = abs(2*x[3]-error) <= 1
            endpoints = ("first",) if name == "once" or m == "first" else ("first", "joint")
            for point in endpoints:
                second = truth+shift/8 if point == "joint" else None
                veto = locate(bg, cut, truth, second)
                hits = locate(x, cut, truth, second) & ~veto
                metrics = dict(positive=hits, absent=veto, offset=displaced,
                               minus1=displaced & (order == -1), plus1=displaced & (order == 1),
                               clock_near=hits & near, high_alerts=high, high_positive=hits & high)
                yield (mode, name, m, point), (cut, live, metrics)


def summary(outcomes):
    for key, (cut, live, metrics) in outcomes.items():
        for pair, part in GROUPS.items():
            counts = [int(metrics[name][part].sum()) if metrics else "" for name in HEADER[8:]]
            yield (*key, pair, cut, len(live[part]), int(live[part].sum()), *counts)


def comparisons(outcomes):
    def pair(finding, name, point, before, after):
        def matched(method):
            return set(np.flatnonzero(outcomes[mode, name, method, point][2]["positive"]))
        return (finding, f"{mode} {name} {point} {before} vs {after}", 3*BLOCKS,
                matched(before), matched(after))
    for mode in ("frozen", "equal"):
        for name in (f"clock{k}" for k in ERRORS):
            yield pair("F55", name, "first", "first", "bank")
            yield pair("F55", name, "joint", "tied", "bank")
        for name in ("clock0", "move3", "move17", "move51", "combined", "once", "reset"):
            yield pair("F56", name, "first", "first", "both")
            for point in ("first", "joint") if name != "once" else ("first",):
                for ref, method in (("tied", "move"), ("tied", "both"), ("move", "both")):
                    yield pair("F56", name, point, ref, method)
        for name in ("clock0", "once", "reset"):
            point = "first" if name == "once" else "joint"
            for ref, method in (("tied", "dense"), ("tied", "soft"), ("dense", "soft")):
                yield pair("F57", name, point, ref, method)


def results():
    return dict(study(parse(read(RESULTS/"uncertain-scores.csv"))))


if __name__ == "__main__":
    emit(HEADER, summary(results()))
