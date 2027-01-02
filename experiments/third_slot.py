"""F72. Audit third-slot triggers, validate the replays and score paired outcomes."""

import argparse
from collections import defaultdict

import numpy as np

from experiments.interruption_analysis import matches
from experiments.nearby import Comparison
from experiments.refinement_scores import RESULTS, STEP, check, emit, peak, read
from experiments.switch import TW, draw, expected, index, rules
from experiments.switch_power import FFT, N, PHASE, ROOT
from experiments.track_reference import keep
from experiments.transfer_scores import METHODS

FIELDS = ("id", "branch", "coarse_tick", "coarse_bin", "coarse_score", "fine_tick", "fine_bin", "fine_score")
HEADER = ("sample", "arm", "span", "when", "searches", "control_searches", "third_reports",
          "n", "controls", "before_extras", "after_extras", "before_raw", "after_raw",
          "before_coincident", "after_coincident", "excluded", "before", "after", "gain", "loss")


def trigger(row, rule):
    reports = rule.reports(row)
    if len(reports) == 2 and all(float(row[m+"_score"]) > 200 for m in reports):
        return reports[1]
    return None


def extract(root=ROOT, rows=None, name="third"):
    rule = rules()
    if list(map(float, (root/"cuts.txt").read_text().split())) != list(rule.cuts):
        raise ValueError("Changed cuts")
    scan = iter(read(root/(name+".csv")))
    masks = iter(read(root/(name+"-estimates.csv")))
    if rows is None:
        rows = read(RESULTS/"anchor-switch-scores.csv")
    for r in rows:
        branch = trigger(r, rule)
        for m in METHODS:
            if not r[m+"_score"]:
                continue
            w = next(scan)
            check(w)
            original = float(r[m+"_rate"]), int(r[m+"_bin"]), float(r[m+"_score"])
            if w["id"] != r["id"] or w["method"] != m or peak(w, "fine") != original:
                raise ValueError("Previous report changed")
        if r["active8"]:
            w = next(masks)
            if any(w[k] != r[k] for k in ("id", "active8", "active12")):
                raise ValueError("Previous mask changed")
        if branch:
            w = next(scan)
            check(w)
            if w["id"] != r["id"] or w["method"] != "third":
                raise ValueError("Unexpected third trigger")
            yield w["id"], branch, *(w[k] for k in FIELDS[2:])
    if next(masks, None) or next(scan, None):
        raise ValueError("Extra GPU rows")


def inputs():
    rows = read(RESULTS/"anchor-switch-scores.csv")
    groups = index(rows, expected())
    extra = iter(read(RESULTS/"third-slot-scores.csv"))
    rule = rules()
    for r in rows:
        branch = trigger(r, rule)
        r["third_score"] = ""
        if branch:
            x = next(extra, None)
            if not x or r["id"] != x["id"] or x["branch"] != branch:
                raise ValueError("Changed third trigger")
            check(x)
            r["third_rate"], r["third_bin"], r["third_score"] = peak(x, "fine")
    if next(extra, None):
        raise ValueError("Unexpected third report")
    return groups, rule


def study():
    groups, rule = inputs()
    data = defaultdict(lambda: (Comparison(), [0]*3))
    for (ratio, arm, target, span), group in groups.items():
        if not span:
            continue
        for key, r in group.items():
            ctrl = groups[ratio, arm, "none", 0][key]
            p = draw(*key)
            sample = "TW" if p.key in TW else "FG"
            times = {"mid": 0.}
            if span != 16:
                times["active"] = p.time

            def third(row):
                return float(row["third_score"] or 0) > rule.cuts[0]

            for when, t in times.items():
                def hit(row, more):
                    return (any(matches(row, r, m, 0., t) for m in rule.reports(row)) or
                            (more and third(row) and matches(row, r, "third", 0., t)))
                comp, counts = data[sample, arm, span, when]
                comp.add(r["id"], ctrl["id"], [(more and third(ctrl), hit(r, more), hit(ctrl, more))
                                               for more in (False, True)])
                counts[0] += bool(r["third_score"])
                counts[1] += bool(ctrl["third_score"])
                counts[2] += third(r)
    return data


def summary(data):
    for key, (comp, counts) in data.items():
        yield *key, *counts, *comp.counts()


def comparisons(data):
    for (sample, arm, span, when), (comp, _) in data.items():
        yield (f"{sample} {arm} {span} segments {when} two vs three", len(comp.ids), *comp.paired())


def independent(x, tracks):
    """Recompute two stages with separate line masks over the entire FFT."""
    bins = np.arange(FFT)
    distances = [((bins-k+FFT//2) % FFT-FFT//2, drift) for drift, k in tracks]

    def trial(tick):
        z = (x*np.exp(PHASE*(tick*STEP))).reshape(16, FFT)
        power = abs(np.fft.fft(z, axis=1))**2/FFT
        for delta, rate in distances:
            power[~keep(delta, rate-tick*STEP, "track")] = 0
        total = power.sum(axis=0)
        i = total.argmax()
        return tick, i, total[i]

    coarse = max(map(trial, range(-160, 161, 16)), key=lambda a: a[2])
    centre = coarse[0]
    fine = [trial(i) for i in range(max(-160, centre-16), min(160, centre+16)+1) if i != centre]
    return coarse, max([coarse]+fine, key=lambda a: a[2])


def reference():
    rows = read(RESULTS/"anchor-switch-scores.csv")
    sampled = set()
    with (ROOT/"inputs.bin").open("rb") as f:
        for w in read(RESULTS/"third-slot-scores.csv"):
            i = int(w["id"])
            r = rows[i]
            key = r["neighbour"], r["source"] in TW
            if key in sampled:
                continue
            sampled.add(key)
            f.seek(i*N//4)
            v = 2.*np.unpackbits(np.frombuffer(f.read(N//4), dtype=np.uint8), bitorder="little")-1
            x = (v[::2]+1j*v[1::2])/np.sqrt(2)
            tracks = [(float(r[m+"_rate"]), int(r[m+"_bin"])) for m in ("primary", w["branch"])]
            for stage, (tick, k, value) in zip(("coarse", "fine"), independent(x, tracks)):
                actual = float(w[stage+"_score"])
                if tick != int(w[stage+"_tick"]) or k != int(w[stage+"_bin"]) or abs(value-actual) > .002:
                    raise ValueError(f"Third peak mismatch at {i}")
                yield i, r["source"], r["neighbour"], stage, tick, k, round(value, 8), actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("scores", "summary", "reference"))
    mode = parser.parse_args().mode
    if mode == "scores":
        emit(FIELDS, extract())
    elif mode == "reference":
        emit(("id", "source", "arm", "stage", "tick", "bin", "numpy", "gpu"), reference())
    else:
        emit(HEADER, summary(study()))
