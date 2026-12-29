"""F50. Compare F49 policies on older workunits, retaining paired placement IDs."""

from collections import defaultdict
from functools import partial

from experiments.interruption_analysis import matches, score
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, emit, read
from experiments.shared_slot import POLICIES, select
from experiments.transfer_inputs import Case, HALF, expected
from experiments.transfer_scores import frozen

HEADER = ("ratio", "neighbour", "target", "span", "when", "policy", "n", "primary",
          "extra8", "extra12", "positive", "absent", "without_tw4", "positive_without_tw4",
          "extras_without_tw4")


def index(rows, cases=None):
    if cases is None:
        cases = expected()
    if len(rows) != len(cases):
        raise ValueError("Incomplete transfer scores")
    primary = threshold()
    groups = defaultdict(dict)
    for i, (c, r) in enumerate(zip(cases, rows)):
        if int(r["id"]) != i or [r[k] for k in Case._fields] != ["" if x is None else str(x) for x in c]:
            raise ValueError(f"Changed case at {i}")
        for m in ("primary", "reach8", "reach12"):
            valid = m == "primary" or score(r, "primary") > primary
            if (valid != bool(r[m+"_score"]) or valid and
                    (not 0 < score(r, m) < float("inf") or not 0 <= int(r[m+"_bin"]) < 65536
                     or not abs(float(r[m+"_rate"])) <= .2000001)):
                raise ValueError(f"Invalid {m} at {i}")
        groups[c.ratio, c.neighbour, c.target, c.span][c.source, c.placement] = r
    return groups


def outcomes(groups, policies=None):
    primary = threshold()
    if policies is None:
        policies = {m: partial(select, cuts=c) for m, c in frozen().items()}
    for key, group in groups.items():
        ratio, shape, target, span = key
        ctrl = groups[ratio, shape, "none", 0]
        points = {"mid": 0.}
        if target == "start":
            points["active"] = (-1+span/16)*HALF
        for point, time in points.items():
            for policy, choose in policies.items():
                triggers, eight, twelve, hits, absent = (set() for _ in range(5))
                for k, r in group.items():
                    branch = choose(r)
                    if score(r, "primary") > primary:
                        triggers.add(k)
                    if branch:
                        (eight if branch == "reach8" else twelve).add(k)
                    if target == "none":
                        continue
                    def found(row):
                        m = choose(row)
                        return (matches(row, r, "primary", primary, time) or
                                (m is not None and matches(row, r, m, 0., time)))
                    if found(ctrl[k if ratio else (k[0], -1)]):
                        absent.add(k)
                    elif found(r):
                        hits.add(k)
                yield (*key, point, policy), (set(group), triggers, eight, twelve, hits, absent)


def study():
    return dict(outcomes(index(read(RESULTS/"transfer-scores.csv"))))


def summary(data):
    def omit(keys):
        return sum(s != "TW4" for s, _ in keys)
    for key, (group, triggers, eight, twelve, hits, absent) in data.items():
        counts = (len(hits), len(absent)) if key[2] != "none" else ("", "")
        yield (*key, len(group), len(triggers), len(eight), len(twelve), *counts,
               omit(group), omit(hits) if key[2] != "none" else "", omit(eight | twelve))


def comparisons(data):
    for (ratio, shape, target, span, when, policy), (group, _, _, _, hits, _) in data.items():
        if not ratio or target == "none" or policy != "shared":
            continue
        for ref in POLICIES[:2]:
            before = data[ratio, shape, target, span, when, ref][4]
            name = f"{ratio}x {shape} {target} {span} {when} {ref} vs shared"
            yield name, len(group), before, hits


if __name__ == "__main__":
    emit(HEADER, summary(study()))
