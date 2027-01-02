"""F50. Validate every GPU peak and keep timings separate from the measured scores."""

import argparse
from math import isfinite
from statistics import median

from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, check, emit, peak, read
from experiments.shared_slot import calibrate
from experiments.transfer_inputs import Case, ROOT, expected

METHODS = ("primary", "reach8", "reach12")
FIELDS = ("id", *Case._fields, "active8", "active12",
          *(m+"_"+k for m in METHODS for k in ("rate", "bin", "score")))


def frozen():
    controls = [r for r in read(RESULTS/"reach-scores.csv")
                if r["split"] == "train" and r["neighbour"] != "none" and r["target"] == "none"]
    return calibrate(controls)


def extract(root=ROOT, expected_cases=expected, anchor=False):
    primary = threshold()
    cases = expected_cases()
    labels = read(root/"inputs.csv")
    if (len(cases) != len(labels) or
            (root/"settings.txt").read_text().split() != [str(len(cases)), str(primary)]):
        raise ValueError("Unexpected transfer settings")
    scan = iter(read(root/("anchor.csv" if anchor else root.name+".csv")))
    positions = iter(read(root/("anchor-estimates.csv" if anchor else "estimates.csv")))
    for i, (case, meta) in enumerate(zip(cases, labels)):
        if ["" if x is None else str(x) for x in case] != list(meta.values()):
            raise ValueError(f"Changed metadata at {i}")
        powers = {}
        timing = {}
        masks = ("", "")
        for method in METHODS:
            r = next(scan, None)
            if not r or int(r["id"]) != i or r["method"] != method:
                raise ValueError(f"Lost {method} at {i}")
            check(r)
            powers[method] = peak(r, "fine")
            timing[method] = float(r["ms"])
            if method == "primary":
                if powers[method][-1] <= primary:
                    break
                p = next(positions, None)
                if not p or not p.get("ms") or int(p["id"]) != i:
                    raise ValueError("Missing measurement")
                masks = int(p["active8"]), int(p["active12"])
                if not 0 <= masks[1] <= masks[0] < 65536 or masks[1] & ~masks[0]:
                    raise ValueError("Inconsistent segment masks")
                timing["measurement"] = float(p["ms"])
        if not all(isfinite(v) and v > 0 for v in timing.values()):
            raise ValueError("Invalid time")
        if len(powers) == 3 and masks[0] == masks[1] and powers["reach8"] != powers["reach12"]:
            raise ValueError("Different peaks with identical masks")
        yield (i, *case, *masks, *(v for m in METHODS for v in powers.get(m, ("", "", "")))), timing
    if next(scan, None) or next(positions, None):
        raise ValueError("Extra results")


def times(records):
    first = frozen()["shared"][0]
    triggered = [(r, t) for r, t in records if "measurement" in t]
    for key in ("primary", "measurement", "reach8", "reach12"):
        values = [t[key] for r, t in records if key in t]
        yield key, len(values), round(median(values), 6), round(sum(values), 3)
    for rule in ("reach8", "reach12", "shared"):
        values = []
        for r, t in triggered:
            cost = t["primary"] + t["measurement"]
            if rule == "shared":
                cost += t["reach8"]
                if r[FIELDS.index("reach8_score")] <= first:
                    cost += t["reach12"]
            else:
                cost += t[rule]
            values.append(cost)
        yield "triggered_"+rule, len(values), round(median(values), 6), round(sum(values), 3)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--timing", action="store_true")
    records = list(extract())
    if parser.parse_args().timing:
        emit(("stage", "n", "median_ms", "total_ms"), times(records))
    else:
        emit(FIELDS, (r for r, t in records))
