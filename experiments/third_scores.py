"""F64. Separate a successful pair, a forecast and evidence in the third spectrum."""

from collections import defaultdict

import numpy as np

from experiments.older_inputs import KEYS
from experiments.refinement_scores import RESULTS, emit, read
from experiments.third_visit import BLOCKS, CASES, FIELDS, LENGTH, METHODS, cases, forecast, trajectory

GROUPS = {"all": slice(None), "TW1-3": slice(0, BLOCKS), "TW4-6": slice(BLOCKS, 2*BLOCKS)}
HEADER = ("mode", "case", "method", "triple", "cut", "support_cut", "n", "alerts",
          "support", "both_cuts", "pair", "wrong_pair", "miss", "coincidence", "position",
          "triple_hit", "false_support", "false_support_good_pair")


def parse(rows, guard=False):
    fg = sorted(read(RESULTS/"fg-sources.csv"), key=lambda r: float(r["jd"]))[:6]
    names = [r["source"] for r in fg]+list(KEYS)
    it = iter(rows)
    data = defaultdict(list)
    for i in range(4):
        split = "train" if i < 2 else "test"
        for case in cases(i, guard):
            a, d, _ = trajectory(i, case, guard)
            for j in range(BLOCKS):
                r = next(it, None)
                if not r or (int(r["triple"]), r["first"], r["second"], r["third"], r["case"],
                             int(r["block"]), float(r["truth"]), float(r["change"])) != (
                        i, *names[3*i:3*i+3], case, j, a[j], d[j]):
                    raise ValueError("Unmatched third visit")
                for m in METHODS:
                    data[split, case, m].append([float(r[m+"_"+k]) for k in FIELDS])
    if next(it, None):
        raise ValueError("Extra trials")
    out = {}
    for key, values in data.items():
        split, case, m = key
        x = np.array(values).T
        score, a, b, c, support = x
        step = (b-a+LENGTH/2) % LENGTH-LENGTH/2
        predicted = b if m == "hold" else forecast(a, b)
        error = (predicted-c+LENGTH/2) % LENGTH-LENGTH/2
        if (not np.isfinite(x).all() or (score <= 0).any() or (support < 0).any() or
                (x[1:4] < 0).any() or (x[1:4] >= LENGTH).any() or (abs(step) > 8+1e-8).any()
                or (abs(error) > .125+1e-8).any() or (c*4 % 1 != 0).any()):
            raise ValueError(f"Invalid forecast {key}")
        if m != "pair":
            base = out[split, case, "pair"]
            if ((score-support > base[0]+1e-8).any() or
                    (m == "predict" and (score+1e-8 < base[0]+base[4]).any())):
                raise ValueError("Inconsistent re-ranking")
        out[key] = x
    for case in ("slip", "reverse", "missing")+(("independent",) if guard else ()):
        if not np.array_equal(out["test", case, "pair"][:4], out["test", "moving", "pair"][:4]):
            raise ValueError("Third visit leaked into pair")
    return out


def cut(scores):
    threshold = np.sort(scores)[-5]
    if len(scores) != 2*BLOCKS or (scores > threshold).sum() != 4:
        raise ValueError("Incomplete or tied controls")
    return threshold


def study(data):
    for mode, split in (("frozen", "train"), ("equal", "test")):
        for case in CASES:
            a, d, c = np.concatenate([trajectory(i, case) for i in (2, 3)], axis=1)
            for method in METHODS:
                x = data["test", case, method]
                calibration = data[split, "pulse", method]
                floor, minimum = cut(calibration[0]), cut(calibration[4])
                alert = x[0] > floor
                support = x[4] > minimum
                both = support & alert
                counts = dict(alerts=alert, support=support, both_cuts=both)
                if not case.endswith("pulse"):
                    ctrl = data["test", "slip_pulse" if case == "slip" else "pulse", method]

                    def matched(z):
                        return (z[0] > floor) & (abs(z[1]-a) <= .5) & (abs(z[2]-a-d) <= .5)

                    coincident = matched(ctrl)
                    pair = matched(x) & ~coincident
                    counts.update(pair=pair, wrong_pair=alert & ~matched(x), miss=~pair,
                                  coincidence=coincident)
                    if case == "missing":
                        counts.update(false_support=both, false_support_good_pair=pair & support)
                    else:
                        correct = pair & (abs(x[3]-c) <= .5)
                        counts.update(position=correct, triple_hit=correct & support)
                yield (mode, case, method), (floor, minimum, counts)


def results():
    return dict(study(parse(read(RESULTS/"third-scores.csv"))))


def summary(data):
    for key, (floor, minimum, counts) in data.items():
        for triple, part in GROUPS.items():
            values = [int(counts[k][part].sum()) if k in counts else "" for k in HEADER[7:]]
            yield *key, triple, floor, minimum, len(counts["alerts"][part]), *values


def comparisons(data):
    for (mode, case, method), (_, _, values) in data.items():
        if method == "pair" or case.endswith("pulse"):
            continue
        for ref in (("pair", "hold") if method == "predict" else ("pair",)):
            before = data[mode, case, ref][2]
            for name in (("pair",) if case == "missing" else ("pair", "triple_hit")):
                yield (f"{mode} {case} {name} recovery, {ref} vs {method}", 2*BLOCKS,
                       set(np.flatnonzero(before[name])), set(np.flatnonzero(values[name])))


if __name__ == "__main__":
    emit(HEADER, summary(results()))
