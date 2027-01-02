"""F66. Matched separation effects with unique bright-only control counts."""

import argparse
from collections import defaultdict
from itertools import combinations

from experiments.nearby import evaluate, index, mixture, training
from experiments.refinement_scores import RESULTS, emit, read
from experiments.spacing_inputs import DISTANCES, ROOT, expected
from experiments.transfer_scores import FIELDS, extract

METHODS = ("pooled", "discount", "narrow")
HEADER = ("arm", "target", "span", "distance", "source", "method", "n", "controls", "extras",
          "raw", "excluded", "positive", "gain", "loss")


def study():
    mixed, _, rules = mixture()
    parallel = index(read(RESULTS/"spacing-scores.csv"), expected())
    result = defaultdict(dict)
    for groups in (mixed, parallel):
        for (ratio, arm, target, span), group in groups.items():
            if target == "none" or not ratio:
                continue
            for (key, place), r in group.items():
                if key in training():
                    continue
                if groups is parallel:
                    j, k = divmod(place, len(DISTANCES))
                    ctrl = groups[ratio, arm, "none", 0][key, -1-j]
                    rows = [(arm, DISTANCES[k], key), (arm, DISTANCES[k], "all"), (arm, "all", "all")]
                else:
                    ctrl = groups[ratio, arm, "none", 0][key, place]
                    rows = [("crossing", "all", "all")]
                tests = [evaluate(r, ctrl, rules[m]) for m in METHODS]
                for name, distance, src in rows:
                    subset = result[name, target, span, distance, src]
                    if r["id"] in subset:
                        raise ValueError("Repeated spacing trial")
                    subset[r["id"]] = ctrl["id"], tests
    return result


def metrics(rows):
    excluded = {i for i, (_, tests) in rows.items() if any(t[2] for t in tests)}
    controls = {ctrl for ctrl, _ in rows.values()}
    for j, m in enumerate(METHODS):
        raw = {i for i, (_, tests) in rows.items() if tests[j][1]}
        extra = {ctrl for ctrl, tests in rows.values() if tests[j][0]}
        yield m, (len(rows), len(controls), len(extra), len(raw), len(excluded)), raw-excluded


def summary(data):
    for key, rows in data.items():
        for m, counts, hits in metrics(rows):
            if m == "pooled":
                base = hits
            yield *key, m, *counts, len(hits), len(hits-base), len(base-hits)


def comparisons(data):
    for (arm, target, span, distance, src), rows in data.items():
        if src != "all":
            continue
        hits = {m: found for m, _, found in metrics(rows)}
        for a, b in combinations(METHODS, 2):
            yield f"{arm} {target} {span} {distance} bins {a} vs {b}", len(rows), hits[a], hits[b]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", action="store_true")
    if parser.parse_args().scores:
        emit(FIELDS, (r for r, _ in extract(ROOT, expected)))
    else:
        emit(HEADER, summary(study()))
