"""F51–52. Score the same one-report searches at two localisation tolerances."""

from collections import defaultdict
from itertools import product

import numpy as np

from experiments.older_inputs import KEYS
from experiments.pulse_blocks import harmonic
from experiments.refinement_scores import RESULTS, emit, read
from experiments.visit_search import BLOCKS, CASES, CONTROLS, GATES, LENGTH, METHODS, PHASE_CASES, ROTATIONS

TOLERANCES = {"exact": .5, "coarse": GATES*ROTATIONS/2}
RULES = ("frozen", "equal")
HEADER = ("mode", "pair", "case", "method", "cut", "n", "alerts", "exact", "absent",
          "harmonic", "coarse", "coarse_absent", "exact_mask", "coarse_mask")


def parse(rows, seed=510, targets=CASES, methods=METHODS):
    fg = [r["source"] for r in sorted(read(RESULTS/"fg-sources.csv"), key=lambda r: float(r["jd"]))[:6]]
    names = fg + list(KEYS)
    pairs = [tuple(names[i:i+2]) for i in range(0, len(names), 2)]
    it = iter(rows)
    data = defaultdict(list)
    for i, (a, b) in enumerate(pairs):
        split = "train" if i < 3 else "test"
        cases = CONTROLS if split == "train" else CONTROLS + targets
        truth = np.random.default_rng([260000+seed, i]).uniform(900, 3200, BLOCKS)
        for case, j in product(cases, range(BLOCKS)):
            r = next(it, None)
            if (r is None or (r["split"], r["a"], r["b"], r["case"], int(r["block"])) !=
                    (split, a, b, case, j) or float(r["truth"]) != truth[j]):
                raise ValueError("Missing or changed visit pair")
            values = [float(r[m+"_"+field]) for m in methods for field in ("score", "bin")]
            data[split, case].append([truth[j], *values])
    if next(it, None):
        raise ValueError("Extra visits")
    result = {}
    for key, records in data.items():
        x = np.array(records)
        scores, bins = x[:, 1::2], x[:, 2::2]
        if (not np.isfinite(x).all() or (scores <= 0).any() or (bins < 0).any()
                or (bins >= LENGTH).any() or (seed == 510 and (bins*4 % 1 != 0).any())):
            raise ValueError("Bad clock winner")
        result[key] = x[:, :1], scores, bins
    return result


def mask(x):
    return np.packbits(x, bitorder="little").tobytes().hex()


def report(data, targets=CASES, methods=METHODS):
    truth, control, frequency = data["test", "pulse"]
    groups = [("all", slice(None)), ("omit_TW4", np.r_[:BLOCKS, 2*BLOCKS:3*BLOCKS])]
    groups += [(f"{KEYS[2*j]}+{KEYS[2*j+1]}", slice(j*BLOCKS, (j+1)*BLOCKS)) for j in range(3)]
    for mode, split in zip(RULES, ("train", "test")):
        background = data[split, "pulse"][1]
        cuts = np.sort(background, axis=0)[-7]
        if not ((background > cuts).sum(axis=0) == 6).all():
            raise ValueError("Tied control scores")
        for case in CONTROLS + targets:
            _, scores, bins = data["test", case]
            alert = scores > cuts
            offsets = alert & harmonic(bins, truth)
            hits, absent = {}, {}
            for point, tolerance in TOLERANCES.items():
                absent[point] = (control > cuts) & (abs(frequency-truth) <= tolerance)
                hits[point] = alert & (abs(bins-truth) <= tolerance) & ~absent[point]
            for pair, part in groups:
                for k, name in enumerate(methods):
                    def n(x):
                        return int(x[part, k].sum())
                    metrics = ("",)*7 if case in CONTROLS else (
                        n(hits["exact"]), n(absent["exact"]), n(offsets),
                        n(hits["coarse"]), n(absent["coarse"]),
                        mask(hits["exact"][part, k]), mask(hits["coarse"][part, k]))
                    yield (mode, pair, case, name, cuts[k], len(scores[part]), n(alert), *metrics)


def comparisons(phase=False):
    cases = PHASE_CASES if phase else CASES
    name = "phase-summary.csv" if phase else "visit-summary.csv"
    rows = [r for r in read(RESULTS/name) if r["pair"] == "all" and r["case"] in cases]
    masks = {}
    for r in rows:
        for point in TOLERANCES:
            raw = bytes.fromhex(r[point+"_mask"])
            hits = {i for i in range(len(raw)*8) if raw[i//8] & (1 << (i % 8))}
            if len(hits) != int(r[point]) or len(raw)*8 != 3*BLOCKS:
                raise ValueError("Inconsistent clock counts")
            masks[r["mode"], r["case"], r["method"], point] = hits
    groups = (("F53", "both", ("joint", "offsets", "phase")),) if phase else (
        ("F51", "joint", ("whole", "first", "louder", "wrong")),
        ("F52", "power", ("joint", "mistimed")))
    for mode, case, point in product(RULES, cases, TOLERANCES):
        for finding, method, refs in groups:
            for ref in refs:
                yield (finding, f"{mode} {case} {point} {ref} vs {method}", 3*BLOCKS,
                       masks[mode, case, ref, point], masks[mode, case, method, point])


if __name__ == "__main__":
    emit(HEADER, report(parse(read(RESULTS/"visit-scores.csv"))))
