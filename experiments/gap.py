"""F68. Transfer one fixed mask and cut pair to the TW backgrounds."""

import argparse
from collections import defaultdict

from experiments.anchor import load, pooled
from experiments.gap_inputs import DISTANCES, ROOT, expected
from experiments.nearby import Comparison, evaluate
from experiments.refinement_scores import RESULTS, emit, read
from experiments.track_inputs import HALF
from experiments.transfer_scores import FIELDS, extract

HEADER = ("arm", "ratio", "when", "slice", "value", "n", "controls", "before_extras",
          "after_extras", "before_raw", "after_raw", "before_coincident", "after_coincident",
          "excluded", "before", "after", "gain", "loss")


def study():
    rule = pooled(read(RESULTS/"mixture-scores.csv"))
    (before, after), _ = load("gap")
    data = defaultdict(Comparison)
    for label, group in before.items():
        ratio, arm, target, _ = label
        if target == "none":
            continue
        times = {"mid": 0.}
        if arm == "early":
            times["active"] = -.5*HALF
        for key, r in group.items():
            src, place = key
            j, k = divmod(place, len(DISTANCES))
            ctrl = ratio, arm, "none", 0
            who = src, -1-j
            slices = [("all", "all"), ("source", src), ("distance", DISTANCES[k])]
            if src != "TW4":
                slices.append(("omit", "TW4"))
            for when, t in times.items():
                outcomes = [evaluate(rows[label][key], rows[ctrl][who], rule, t) for rows in (before, after)]
                if arm in ("central", "early") and when == "mid":
                    data["both_gaps", "all", "mid", "all", "all"].add(
                        r["id"], before[ctrl][who]["id"], outcomes)
                for kind, value in slices:
                    for strength in (ratio, "all"):
                        data[arm, strength, when, kind, value].add(r["id"], before[ctrl][who]["id"], outcomes)
    return data


def summary(data):
    for key, trial in data.items():
        yield *key, *trial.counts()


def comparisons(data):
    for strength in (4, 16, 64, "all"):
        a, b = (data["early", strength, t, "all", "all"] for t in ("mid", "active"))
        if a.ids != b.ids:
            raise ValueError("Changed time comparison")
        exclude = set.union(*a.absent, *b.absent)
        yield (f"early {strength} anchor midpoint vs active centre", len(a.ids),
               a.raw[1]-exclude, b.raw[1]-exclude)
    for (arm, ratio, when, kind, value), trial in data.items():
        if kind != "source":
            group = "pooled" if kind == "all" else f"{kind} {value}"
            yield (f"{arm} {ratio} {when} {group} original vs anchor",
                   len(trial.ids), *trial.paired())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", action="store_true")
    if parser.parse_args().scores:
        emit(FIELDS, (r for r, _ in extract(ROOT, expected)))
    else:
        emit(HEADER, summary(study()))
