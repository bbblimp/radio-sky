"""Verify F32 outputs and score F33 at thresholds derived from independent noise."""

import argparse
import csv
from math import sqrt
from pathlib import Path
import sys

from experiments.refinement_inputs import ROOT, samples
from experiments.refine_drift import STEP, hit

STAGES = ("coarse", "fine")
RESULTS = Path("results")


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def emit(headers, rows):
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(headers)
    out.writerows(rows)


def check(row):
    for stage in STAGES:
        if (not 0 <= int(row[stage+"_bin"]) < 65536
                or not -160 <= int(row[stage+"_tick"]) <= 160
                or not 0 < float(row[stage+"_score"]) < float("inf")):
            raise ValueError("Bad winner")
    if (int(row["coarse_tick"]) % 16 or abs(int(row["fine_tick"])-int(row["coarse_tick"])) > 16
            or float(row["fine_score"]) < float(row["coarse_score"])):
        raise ValueError("Inconsistent stages")


def cases():
    fixtures = read(ROOT/"fixtures.csv")
    for i, (key, case, j, data, centre, rate) in enumerate(samples()):
        expected = [str(i), key, case, str(j), "" if centre is None else str(centre),
                    "" if rate is None else str(rate)]
        if list(fixtures[i].values()) != expected or (ROOT/f"{i}.bin").read_bytes() != data.tobytes():
            raise ValueError(f"Fixture changed at {i}")
    if len(fixtures) != i+1:
        raise ValueError("Fixture count mismatch")
    return fixtures


def peak(r, stage):
    return int(r[stage+"_tick"])*STEP, int(r[stage+"_bin"]), float(r[stage+"_score"])


def compare(fixtures):
    rows = read(ROOT/"parity.csv")
    ref = read(RESULTS/"refine-drift.csv")
    if len(rows) != 104 or len(ref) != 52:
        raise ValueError("Missing parity cases")
    for i, r in enumerate(rows):
        check(r)
        j = i//2
        x, f = ref[j], fixtures[j]
        if (int(r["id"]) != j or r["method"] != ("cpu", "gpu")[i%2]
                or not 0 < float(r["ms"]) < float("inf")
                or any(x[k] != f[k] for k in ("source", "case"))):
            raise ValueError("Bad parity row")
        values = []
        for stage in STAGES:
            rate, index, score = peak(r, stage)
            detected = "" if not f["centre"] else int(hit(float(f["rate"]), float(f["centre"]),
                                                            (rate, index, score)))
            values.extend([round(rate, 6), index, score, detected,
                           abs(float(x[stage+"_score"])-score),
                           int(abs(rate-float(x[stage+"_rate"])) > 1e-9),
                           int(index != int(x[stage+"_bin"])), int(str(detected) != x[stage+"_hit"])])
        yield f["source"], f["case"], r["method"], r["ms"], *values


def noise():
    rows = read(ROOT/"noise.csv")
    if len(rows) != 8192:
        raise ValueError("Incomplete noise sample")
    for i, r in enumerate(rows):
        check(r)
        if r["method"] != ("train", "check")[i//4096] or int(r["id"]) != i%4096:
            raise ValueError("Noise sample mismatch")
        yield r["method"], r["id"], r["coarse_score"], r["fine_score"]


def limits(training, budget=41):
    return {m: sorted(float(r[m]) for r in training)[-budget-1] for m in STAGES}


def wilson(k, n):
    z = 1.95996398454
    p = k/n
    mid = (p + z*z/(2*n))/(1 + z*z/n)
    radius = z*sqrt(p*(1-p)/n + z*z/(4*n*n))/(1 + z*z/n)
    return max(0., mid-radius), min(1., mid+radius)


def alarm_table(data):
    samples_by_set = {name: [r for r in data if r["sample"] == name] for name in ("train", "check")}
    cuts = limits(samples_by_set["train"])
    for name, items in samples_by_set.items():
        if len(items) != 4096:
            raise ValueError("Missing noise rows")
        for m, applied in (("coarse", "coarse"), ("fine", "coarse"), ("fine", "fine")):
            count = sum(float(r[m]) > cuts[applied] for r in items)
            interval = wilson(count, len(items)) if name == "check" else ("", "")
            yield name, m, applied, cuts[applied], len(items), count, count/len(items), *interval


def score(r, ctrl, stage, cut, f):
    estimate = peak(r, stage)
    trigger = int(estimate[2] > cut)
    if ctrl is None:
        return (*estimate, trigger, "", "", "")
    truth = float(f["rate"]), float(f["centre"])
    target = hit(*truth, estimate)
    blank = peak(ctrl, stage)
    coincidence = hit(*truth, blank) and blank[2] > cut
    return (*estimate, trigger, int(target), int(coincidence), int(trigger and target and not coincidence))


def challenge(fixtures, data):
    cuts = limits([r for r in data if r["sample"] == "train"])
    raw = read(ROOT/"fg.csv")
    if len(raw) != 510 or len(fixtures) != 562:
        raise ValueError("Missing FG trials")
    controls = {}
    for i, (r, f) in enumerate(zip(raw, fixtures[52:]), 52):
        check(r)
        if int(r["id"]) != i or r["method"] != "gpu":
            raise ValueError("Unexpected FG result")
        source, label = f["source"], f["case"]
        if label in ("original", "interference"):
            controls[source, label] = r
            ctrl = None
        else:
            ctrl = controls[source, "interference" if label == "crowded" else "original"]
        fields = []
        for stage in STAGES:
            fields.extend(score(r, ctrl, stage, cuts[stage], f))
        yield source, label, f["placement"], f["centre"], f["rate"], *fields


def columns(names):
    return [s+"_"+k for s in STAGES for k in names.split()]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("parity", "noise", "cuts", "fg"))
    mode = parser.parse_args().table
    if mode == "parity":
        emit(["source", "case", "method", "ms", *columns("rate bin score hit error rate_change bin_change hit_change")],
             compare(cases()))
    elif mode == "noise":
        emit(("sample", "id", "coarse", "fine"), noise())
    elif mode == "cuts":
        emit(("sample", "stage", "cut_from", "cut", "n", "alerts", "fraction", "low95", "high95"),
             alarm_table(read(RESULTS/"drift-noise.csv")))
    else:
        emit(["source", "case", "placement", "centre", "rate", *columns("rate bin score alert hit absent positive")],
             challenge(cases(), read(RESULTS/"drift-noise.csv")))
