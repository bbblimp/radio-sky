"""F58. Compare fixed, pooled and primary-score-conditional secondary thresholds."""

import argparse
from bisect import bisect_right
from collections import Counter
from dataclasses import dataclass

from experiments.interruption_analysis import limit, score
from experiments.mixture_inputs import KEYS, ROOT, expected, training
from experiments.refinement_scores import RESULTS, emit, read
from experiments.shared_slot import select
from experiments.transfer import HEADER, index, outcomes
from experiments.transfer_scores import FIELDS, extract, frozen


@dataclass(frozen=True)
class Policy:
    boundaries: tuple
    cuts: tuple

    def group(self, row):
        return bisect_right(self.boundaries, score(row, "primary"))

    def __call__(self, row):
        return select(row, self.cuts[self.group(row)])


def allocate(rows, n):
    cut8 = limit(rows, "reach8", n)
    remaining = [r for r in rows if score(r, "reach8") <= cut8]
    cut12 = limit(remaining, "reach12", n)
    if len(rows)-len(remaining) != n or sum(score(r, "reach12") > cut12 for r in remaining) != n:
        raise ValueError("Ties at calibration boundary")
    return cut8, cut12


def calibrate(controls):
    if (len(controls) != 840 or {r["source"] for r in controls} != training() or
            any(r["target"] != "none" or r["neighbour"] == "none" for r in controls)):
        raise ValueError("Only FG training controls are eligible")
    ordered = sorted(controls, key=lambda r: score(r, "primary"))
    edges = []
    for i in (280, 560):
        left, right = [score(ordered[j], "primary") for j in (i-1, i)]
        if left >= right:
            raise ValueError("Cannot separate primary score groups")
        edges.append((left+right)/2)
    return {"original": Policy((), (frozen()["shared"],)),
            "pooled": Policy((), (allocate(controls, 21),)),
            "conditional": Policy(tuple(edges), tuple(allocate(ordered[i:i+280], 7)
                                                       for i in range(0, 840, 280)))}


def study():
    rows = read(RESULTS/"mixture-scores.csv")
    groups = index(rows, expected())
    controls = [r for r in rows if r["source"] in training()]
    rules = calibrate(controls)
    test = {key: {k: r for k, r in group.items() if k[0] not in training()}
            for key, group in groups.items()}
    if any(len(group) != (10 if key == (0, "none", "none", 0) else 40) for key, group in test.items()):
        raise ValueError("Incomplete evaluation")
    return controls, rules, dict(outcomes(test, rules))


def cuts(controls, rules):
    for name, rule in rules.items():
        for i, (cut8, cut12) in enumerate(rule.cuts):
            counts = Counter(rule(r) for r in controls if rule.group(r) == i)
            yield (name, i, rule.boundaries[i-1] if i else "",
                   rule.boundaries[i] if i < len(rule.boundaries) else "",
                   cut8, cut12, sum(counts.values()), counts["reach8"], counts["reach12"])


def summary(data):
    for key, sets in data.items():
        for src in ("all", *[k for k in KEYS if k not in training()]):
            counts = [len(s) if src == "all" else sum(k[0] == src for k in s) for s in sets]
            if key[2] == "none":
                counts[4:] = ["", ""]
            yield (*key, src, *counts)


def comparisons(data):
    for (ratio, shape, target, span, when, policy), (group, _, _, _, hits, _) in data.items():
        if ratio and target != "none" and policy != "original":
            before = data[ratio, shape, target, span, when, "original"][4]
            yield f"{ratio}x {shape} {target} {span} {when} original vs {policy}", len(group), before, hits


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("scores", "cuts", "summary"))
    args = parser.parse_args()
    if args.table == "scores":
        emit(FIELDS, (r for r, _ in extract(ROOT, expected)))
    elif args.table == "cuts":
        emit(("policy", "group", "minimum", "below", "cut8", "cut12", "n", "extra8", "extra12"),
             cuts(*study()[:2]))
    else:
        emit((*HEADER[:6], "source", *HEADER[6:12]), summary(study()[2]))
