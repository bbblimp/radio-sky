"""F67. Restrict the segment mask only where the primary is well established."""

import argparse
from collections import defaultdict

from experiments import gap_inputs, mixture_inputs as mix, spacing_inputs as sweep
from experiments.mixture import calibrate, training
from experiments.nearby import Comparison, Rule, evaluate
from experiments.neighbours import threshold
from experiments.transfer import index
from experiments.refinement_scores import RESULTS, emit, read
from experiments.transfer_scores import FIELDS, extract

HEADER = ("sample", "arm", "target", "span", "slice", "value", "policy", "cut8", "cut12",
          "n", "controls", "before_extras", "after_extras", "before_raw", "after_raw",
          "before_coincident", "after_coincident", "excluded", "before", "after", "gain", "loss",
          "both8_before", "both8_after", "both12_before", "both12_after")
INPUTS = {"spacing": sweep, "mixture": mix, "gap": gap_inputs}
CENTRAL = (1 << 7) | (1 << 8)


def validate(before, after):
    if len(before) != len(after):
        raise ValueError("Unmatched experiments")
    for r, s in zip(before, after):
        for m in ("primary", "reach8", "reach12"):
            if m != "primary":
                field = "active"+m[5:]
                if int(s[field] or 0) & ~int(r[field] or 0):
                    raise ValueError("Mask gained segments")
                if r[field] != s[field]:
                    continue
            if any(r[m+"_"+k] != s[m+"_"+k] for k in ("rate", "bin", "score")):
                raise ValueError(f"Changed {m} with same mask at {r['id']}")


def load(name):
    cases = INPUTS[name].expected()
    before, after = [read(RESULTS/(prefix+name+"-scores.csv")) for prefix in ("", "anchor-")]
    groups = index(before, cases), index(after, cases)
    validate(before, after)
    return groups, (before, after)


def pooled(rows):
    controls = [r for r in rows if r["source"] in training()]
    return Rule(threshold(), calibrate(controls)["pooled"].cuts[0])


def compare(name, groups, baseline, alternatives):
    previous, current = groups
    counts = defaultdict(Comparison)
    masks = defaultdict(lambda: [0]*4)
    for label, group in previous.items():
        ratio, arm, target, span = label
        if not ratio or target == "none":
            continue
        for (src, j), r in group.items():
            if src in training():
                continue
            who = src, j
            slices = [("all", "all"), ("source", src)]
            if name == "spacing":
                draw, k = divmod(j, len(sweep.DISTANCES))
                who = src, -1-draw
                slices.append(("distance", sweep.DISTANCES[k]))
            else:
                slices.extend((("ratio", ratio), ("shape", arm)))
            ctrl = ratio, arm, "none", 0
            s = current[label][src, j]
            first = evaluate(r, previous[ctrl][who], baseline)
            active = [int(x[f"active{m}"] or 0) & CENTRAL == CENTRAL for m in (8, 12) for x in (r, s)]
            for method, rule in alternatives.items():
                second = evaluate(s, current[ctrl][who], rule)
                for kind, value in slices:
                    key = (name, arm if name == "spacing" else "all", target, span, kind, value,
                           method, *rule.cuts)
                    counts[key].add(r["id"], previous[ctrl][who]["id"], (first, second))
                    for i, flag in enumerate(active):
                        masks[key][i] += flag
    return {k: (c, masks[k]) for k, c in counts.items()}


def study():
    groups, (old, new) = load("mixture")
    baseline = pooled(old)
    rules = {"fixed": baseline, "refit": pooled(new)}
    data = compare("mixture", groups, baseline, rules)
    data.update(compare("spacing", load("spacing")[0], baseline, rules))
    return data


def summary(data):
    for key, (trial, masks) in data.items():
        yield *key, *trial.counts(), *masks


def comparisons(data):
    for key, (trial, _) in data.items():
        sample, arm, target, span, kind, value, method, _, _ = key
        if kind not in ("all", "distance", "ratio"):
            continue
        group = "combined" if kind == "all" else f"{kind} {value}"
        yield (f"{sample} {arm} {target} {span} {group} original vs anchor {method}",
               len(trial.ids), *trial.paired())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scores", choices=INPUTS)
    choice = parser.parse_args().scores
    if choice:
        dataset = INPUTS[choice]
        emit(FIELDS, (r for r, _ in extract(dataset.ROOT, dataset.expected, anchor=True)))
    else:
        emit(HEADER, summary(study()))
