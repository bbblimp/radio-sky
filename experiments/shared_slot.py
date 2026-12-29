"""F49. Two measurements can compete for one additional report after the primary."""

from experiments.interruption_analysis import index, limit, matches, score
from experiments.interruption_inputs import HALF, REACH, RESERVE, SHAPES
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, emit, read

POLICIES = ("reach8", "reach12", "shared")


def calibrate(controls):
    if len(controls) != 280:
        raise ValueError("Expected five calibration recordings")
    first = limit(controls, "reach8", 7)
    left = [r for r in controls if score(r, "reach8") <= first]
    return {"reach8": (limit(controls, "reach8", 14), None),
            "reach12": (None, limit(controls, "reach12", 14)),
            "shared": (first, limit(left, "reach12", 7))}


def select(row, cuts):
    for method, cut in zip(POLICIES[:2], cuts):
        if cut is not None and score(row, method) > cut:
            return method
    return None


def evaluate(groups, limits):
    primary = threshold()
    for (split, shape, target), group in groups.items():
        for policy, cuts in limits.items():
            choices = [select(r, cuts) for r in group.values()]
            triggers = sum(score(r, "primary") > primary for r in group.values())
            counts = len(group), triggers, choices.count("reach8"), choices.count("reach12")
            hits, coincident, active = set(), set(), set()
            if target != "none":
                for key, r in group.items():
                    ctrl = groups[split, shape, "none"][key if shape != "none" else (key[0], -1)]

                    def detected(row, time):
                        branch = select(row, cuts)
                        return (matches(row, r, "primary", primary, time) or
                                (branch is not None and matches(row, r, branch, 0., time)))

                    if detected(ctrl, 0.):
                        coincident.add(key)
                    elif detected(r, 0.):
                        hits.add(key)
                    if target == "start" and detected(r, -.75*HALF) and not detected(ctrl, -.75*HALF):
                        active.add(key)
            yield (split, shape, target, policy), (counts, hits, coincident, active)


def study():
    earlier = read(RESULTS/"reach-scores.csv")
    pg = index(earlier, REACH)
    fg = index([r for r in earlier if r["split"] == "train"]+read(RESULTS/"reserve-scores.csv"), RESERVE)
    groups = {(("PG" if k == "test" else k), s, t): rows for (k,s,t), rows in pg.items()}
    groups.update({("FG", s, t): rows for (k,s,t), rows in fg.items() if k == "test"})
    cuts = calibrate([r for s in SHAPES for r in groups["train",s,"none"].values()])
    return cuts, dict(evaluate(groups, cuts))


def summary(cuts, outcomes):
    for key, (counts, hits, absent, active) in outcomes.items():
        split, shape, target, method = key
        metrics = ("", "", "") if target == "none" else (
            len(hits), len(absent), len(active) if target == "start" else "")
        yield *key, *cuts[method], *counts, *metrics


def comparisons(outcomes):
    for (split, shape, target, policy), (counts, hits, _, active) in outcomes.items():
        if split not in ("PG", "FG") or shape == "none" or target == "none" or policy != "shared":
            continue
        for ref in POLICIES[:2]:
            _, before, _, initial = outcomes[split,shape,target,ref]
            name = f"{split} {shape} {target} {ref} vs shared"
            yield name, counts[0], before, hits
            if target == "start":
                yield name+" active", counts[0], initial, active


if __name__ == "__main__":
    emit(("split", "neighbour", "target", "method", "cut8", "cut12", "n", "primary", "extra8",
          "extra12", "positive", "absent", "active_positive"), summary(*study()))
