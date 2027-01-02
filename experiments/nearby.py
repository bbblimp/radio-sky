"""F62–63. Compare an oracle exclusion and an observable duplicate penalty."""

import argparse
from collections import defaultdict
from dataclasses import dataclass

from experiments.drift_search import FFT
from experiments.interruption_analysis import matches, score
from experiments.mixture import calibrate, expected as mixture_cases, training
from experiments.nearby_inputs import HALF, PEAKS, PLACES, ROOT, WIDTH, expected
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, emit, read
from experiments.shared_slot import select
from experiments.transfer import index
from experiments.transfer_scores import FIELDS, extract

HEADER = ("study", "arm", "target", "span", "region", "slice", "value", "baseline", "alternative",
          "n", "controls", "before_extras", "after_extras", "before_raw", "after_raw",
          "before_coincident", "after_coincident", "excluded", "before", "after", "gain", "loss")


def close(row, method, width=12):
    """Maximum separation over the central half for two nearby linear tracks."""
    distance = (int(row[method+"_bin"])-int(row["primary_bin"])+FFT//2) % FFT-FFT//2
    drift = float(row[method+"_rate"])-float(row["primary_rate"])
    return abs(distance)+abs(drift)*HALF/(2*WIDTH) <= width


def discount(row, width=12):
    adjusted = row.copy()
    for m in ("reach8", "reach12"):
        if score(row, m) and close(row, m, width):
            adjusted[m+"_score"] = score(row, m)/4
    return adjusted


@dataclass(frozen=True)
class Rule:
    primary: float
    cuts: tuple
    penalty: int = 0
    veto: bool = False

    def reports(self, row):
        if score(row, "primary") <= self.primary:
            return ()
        branch = select(discount(row, self.penalty) if self.penalty else row, self.cuts)
        chosen = ("primary", branch) if branch else ("primary",)
        if not self.veto:
            return chosen
        f, drift = PEAKS[row["source"]]
        original = {"centre": f, "rate": drift}
        return tuple(m for m in chosen if not matches(row, original, m, 0., 0.))


def policies(controls):
    rules = calibrate(controls)
    primary = threshold()
    original = rules["original"].cuts[0]
    adjusted = calibrate([discount(r) for r in controls])["pooled"].cuts[0]
    narrow = calibrate([discount(r, 5) for r in controls])["pooled"].cuts[0]
    return {"shared": Rule(primary, original), "veto": Rule(primary, original, veto=True),
            "pooled": Rule(primary, rules["pooled"].cuts[0]),
            "discount": Rule(primary, adjusted, penalty=12),
            "narrow": Rule(primary, narrow, penalty=5)}


def mixture():
    rows = read(RESULTS/"mixture-scores.csv")
    groups = index(rows, mixture_cases())
    train = [r for r in rows if r["source"] in training()]
    return groups, train, policies(train)


def cuts():
    _, train, rules = mixture()
    for name in ("shared", "pooled", "discount", "narrow"):
        rule = rules[name]
        counts = [m for r in train for m in rule.reports(r)]
        yield name, rule.primary, *rule.cuts, len(train), counts.count("reach8"), counts.count("reach12")


class Comparison:
    def __init__(self):
        self.ids = set()
        self.controls = set()
        self.extra = [set(), set()]
        self.raw = [set(), set()]
        self.absent = [set(), set()]

    def add(self, key, control, decisions):
        if key in self.ids:
            raise ValueError("Duplicate target")
        self.ids.add(key)
        self.controls.add(control)
        for j, (extra, found, coincident) in enumerate(decisions):
            if extra:
                self.extra[j].add(control)
            if found:
                self.raw[j].add(key)
            if coincident:
                self.absent[j].add(key)

    def paired(self):
        excluded = self.absent[0] | self.absent[1]
        return self.raw[0]-excluded, self.raw[1]-excluded

    def counts(self):
        a, b = self.paired()
        return (len(self.ids), len(self.controls), *map(len, self.extra), *map(len, self.raw),
                *map(len, self.absent), len(self.absent[0] | self.absent[1]),
                len(a), len(b), len(b-a), len(a-b))


def evaluate(r, ctrl, rule, time=0.):
    reports = rule.reports(ctrl)

    def found(row, peaks):
        return any(matches(row, r, m, 0., time) for m in peaks)
    return any(m != "primary" for m in reports), found(r, rule.reports(r)), found(ctrl, reports)


def study(near=True):
    mixed, _, rules = mixture()
    result = defaultdict(Comparison)
    groups = index(read(RESULTS/"nearby-scores.csv"), expected()) if near else mixed
    for (ratio, arm, target, span), group in groups.items():
        if target == "none" or (not near and not ratio):
            continue
        for (key, place), r in group.items():
            if key in training():
                continue
            control = place
            slices = [("all", "all"), ("source", key)]
            pairs = [("pooled", "discount")]
            if near:
                draw, shift, offset, drift = PLACES[place]
                if arm != "parallel":
                    control = -1-draw
                region = "translated" if shift else "peak"
                slices.extend((("distance", abs(offset)), ("drift", drift),
                               ("offset_drift", f"{offset}/{drift}"), ("draw", draw)))
                pairs.append(("shared", "veto"))
            else:
                region = "crossing"
                slices.extend((("ratio", ratio), ("shape", arm)))
            ctrl = groups[ratio, arm, "none", 0][key, control]
            for before, after in pairs:
                decisions = [evaluate(r, ctrl, rules[name]) for name in (before, after)]
                for kind, value in slices:
                    label = ("nearby" if near else "mixture", arm if near else "all",
                             target, span, region, kind, value, before, after)
                    result[label].add(r["id"], ctrl["id"], decisions)
    return result


def summary(data):
    for key, trial in data.items():
        yield *key, *trial.counts()


def comparisons(data):
    for key, trial in data.items():
        study_name, arm, target, span, region, kind, value, before, after = key
        if kind not in ("all", "ratio", "distance", "drift"):
            continue
        group = "combined" if kind == "all" else f"{kind} {value}"
        name = f"{study_name} {arm} {target} {span} {region} {group} {before} vs {after}"
        yield "F62" if after == "veto" else "F63", name, len(trial.ids), *trial.paired()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("scores", "cuts", "mixture", "nearby"))
    table = parser.parse_args().table
    if table == "scores":
        emit(FIELDS, (r for r, _ in extract(ROOT, expected)))
    elif table == "cuts":
        emit(("policy", "primary", "cut8", "cut12", "n", "extra8", "extra12"), cuts())
    else:
        emit(HEADER, summary(study(table == "nearby")))
