"""F70. Localise existing anchored secondary reports without injection metadata."""

from collections import defaultdict

import numpy as np

from experiments.interruption_analysis import matches
from experiments.refinement_scores import RESULTS, emit, read
from experiments.switch import TW, draw, expected, index
from experiments.switch_power import accepted
from experiments.switch_inputs import SECONDS

TIMES = ("mid", "pair", "window", "known")
HEADER = ("sample", "arm", "span", "time", "n", "reports", "controls", "excluded",
          "frequency", "at_true_time", "time_close", "joint", "width_correct")


def strongest(power, widths=(2, 4)):
    """Return centre in segment units, and width. Ties favour shorter then earlier."""
    x = np.asarray(power, dtype=float)
    if x.shape != (16,) or not np.isfinite(x).all() or (x < 0).any():
        raise ValueError("Invalid segment powers")
    def candidate(width):
        total = np.convolve(x, np.ones(width), mode="valid")
        j = int(total.argmax())
        return (total[j]-width)/np.sqrt(width), j+width/2, width
    return max((candidate(w) for w in widths), key=lambda r: r[0])[1:]


def estimates():
    rows = iter(read(RESULTS/"switch-powers.csv"))
    times = {}
    for r, branch in accepted():
        row = next(rows, None)
        if not row or row["id"] != r["id"] or row["branch"] != branch:
            raise ValueError("Missing or reordered power measurements")
        power = np.array([float(row[f"p{j}"]) for j in range(16)])
        used = int(row["used"])
        if (abs(power.sum()-float(r[branch+"_score"])) > .002 or not 0 < used < 65536
                or any(v and not used & (1 << j) for j, v in enumerate(power))):
            raise ValueError("Segment sum or eligibility changed")
        times[r["id"]] = (branch, strongest(power, (2,)), strongest(power))
    if next(rows, None):
        raise ValueError("Surplus power measurements")
    return times


def evaluate(row, target, timing, centre):
    if row["id"] not in timing:
        return {}
    m, pair, window = timing[row["id"]]
    candidates = dict(mid=(8., 0), pair=pair, window=window, known=(centre, 0))
    return {name: (matches(row, target, m, 0., (t-8)*SECONDS), abs(t-centre) <= 1, width)
            for name, (t, width) in candidates.items()}


def study():
    groups = index(read(RESULTS/"anchor-switch-scores.csv"), expected())
    timing = estimates()
    results = defaultdict(lambda: defaultdict(set))
    for (ratio, arm, target, span), group in groups.items():
        if target != "burst":
            continue
        for key, r in group.items():
            p = draw(*key)
            ctrl = groups[ratio, arm, "none", 0][key]
            sample = "TW" if p.key in TW else "FG"
            found = evaluate(r, r, timing, p.centre)
            absent = evaluate(ctrl, r, timing, p.centre)
            for method in TIMES:
                points = results[sample, arm, span, method]
                idx = r["id"]
                points["n"].add(idx)
                if found:
                    points["reports"].add(idx)
                if absent:
                    points["controls"].add(ctrl["id"])
                if any(v[0] for v in absent.values()):
                    points["excluded"].add(idx)
                    continue
                if not found:
                    continue
                hit, close, width = found[method]
                for name, ok in (("frequency", hit), ("at_true_time", found["known"][0]),
                                 ("time_close", close), ("joint", close and found["known"][0]),
                                 ("width_correct", width == span)):
                    if ok:
                        points[name].add(idx)
    return results


def summary(data):
    for key, measures in data.items():
        yield (*key, *(len(measures[k]) if k != "width_correct" or key[-1] in ("pair", "window")
                       else "" for k in HEADER[4:]))


def comparisons(data):
    for (sample, arm, span, method), metrics in data.items():
        if method == "mid":
            continue
        baseline = data[sample, arm, span, "mid"]
        for label in ("frequency", "joint"):
            yield (f"{sample} {arm} {span} segments {label} midpoint vs {method}", len(metrics["n"]),
                   baseline[label], metrics[label])


if __name__ == "__main__":
    emit(HEADER, summary(study()))
