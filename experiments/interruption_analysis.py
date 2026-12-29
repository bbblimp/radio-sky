"""F43–45. Calibrate secondary load separately and score matched weak targets."""

from collections import defaultdict
from itertools import product

from experiments.interruption_inputs import GAPS, REACH, RESERVE, ROOT, SHAPES, directory
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, emit, read
from experiments.track_inputs import HALF, WIDTH
from experiments.track_scores import LOCAL_METHODS, methods

MODES = ("original", "frozen", "pooled", "within")
MASKS = LOCAL_METHODS[1:]


def score(r, method):
    return float(r[method+"_score"] or 0)


def limit(rows, method, budget):
    values = sorted((score(r, method) for r in rows), reverse=True)
    if len(values) <= budget or values[budget] <= 0:
        raise ValueError("Insufficient secondary candidates")
    return values[budget]


def index(rows, root=ROOT):
    """Return keyed arms, rejecting missing controls, duplicate placements and changed truths."""
    groups = defaultdict(dict)
    for r in rows:
        key = r["split"], r["neighbour"], r["target"]
        who = r["source"], int(r["placement"])
        if who in groups[key]:
            raise ValueError(f"Duplicate {key} {who}")
        groups[key][who] = r
    for split, n in (("train", 5), ("test", 4 if root == REACH else 10)):
        originals = groups[split, "none", "none"]
        if len(originals) != n or any(j != -1 for _, j in originals):
            raise ValueError("Unmatched originals")
        repeats = 4 if split == "test" and root == RESERVE else 16 if n == 4 else 8
        names = {(s, j) for s, _ in originals for j in range(repeats)}
        full = groups[split, "none", "full"]
        for shape in ("none", *SHAPES):
            for target in ("none", "full", *GAPS):
                if shape == target == "none" or (target in GAPS and shape not in ("none", *GAPS)):
                    continue
                group = groups[split, shape, target]
                if group.keys() != names or full.keys() != names:
                    raise ValueError(f"Missing placements for {split} {shape} {target}")
                for k, r in group.items():
                    if any(r[f] != full[k][f] for f in ("centre", "rate", "bright_rate", "direction")):
                        raise ValueError("Changed placement")
    if groups["train","none","none"].keys() & groups["test","none","none"].keys():
        raise ValueError("Recording used in both splits")
    return groups


def cuts(groups, original, root):
    controls = {split: [r for shape in SHAPES for r in groups[split, shape, "none"].values()]
                for split in ("train", "test")}
    result = {}
    for m in methods(root)[1:]:
        result["original", m, "*"] = original
        result["frozen", m, "*"] = limit(controls["train"], m, 14)
        result["pooled", m, "*"] = limit(controls["test"], m, 22 if root == REACH else 28)
        if root == ROOT:
            for shape in SHAPES:
                result["within", m, shape] = limit(groups["test", shape, "none"].values(), m, 4)
    return result


def matches(row, target, method, cut, when):
    if score(row, method) <= cut:
        return False
    drift = float(row[method+"_rate"])-float(target["rate"])
    offset = float(row[method+"_bin"])-float(target["centre"])
    return abs(drift) <= .01+1e-12 and abs(offset+when*drift/WIDTH) <= .5


def outcomes(group, controls, method, primary, cut, when=0.):
    def found(row, truth):
        return (matches(row, truth, "primary", primary, when)
                or matches(row, truth, method, cut, when))
    hits, coincidences = set(), 0
    for key, target in group.items():
        control = controls[(key[0], -1) if target["neighbour"] == "none" else key]
        absent = found(control, target)
        coincidences += absent
        if not absent and found(target, target):
            hits.add(key)
    return hits, coincidences


def results(groups, root):
    primary = threshold()
    limits = cuts(groups, primary, root)
    for (split, shape, target), group in groups.items():
        for mode in MODES[:-1] if root == REACH else MODES:
            if (split != "test" and mode in ("pooled", "within")) or (mode == "within" and shape == "none"):
                continue
            for method in methods(root):
                if method == "primary" and mode != "original":
                    continue
                cut = primary if method == "primary" else limits[mode, method, shape if mode == "within" else "*"]
                triggers = sum(score(r,"primary") > primary for r in group.values())
                extras = 0 if method == "primary" else sum(score(r, method) > cut for r in group.values())
                points = {}
                if target != "none":
                    controls = groups[split, shape, "none"]
                    points["mid"] = outcomes(group, controls, method, primary, cut)
                    if target == "start":
                        points["active"] = outcomes(group, controls, method, primary, cut, -.75*HALF)
                yield (split, shape, target, mode, method), (len(group), cut, triggers, extras, points)


def table(data):
    for key, (n, cut, triggers, extras, points) in data.items():
        fields = []
        for name in ("mid", "active"):
            if name in points:
                hits, absent = points[name]
                fields.extend((len(hits), absent))
            else:
                fields.extend(("", ""))
        yield *key, n, cut, triggers, extras, *fields


def comparisons(data):
    """Yield paired sets for the impact table. Every set is keyed by recording and placement."""
    def get(shape, target, mode, method, point="mid"):
        return data["test",shape,target,mode,method][4][point][0]
    for shape in SHAPES:
        yield ("F43", f"{shape} original track vs fit", get(shape, "full", "original", "track"),
               get(shape, "full", "original", "fit"))
        for mode, local in product(MODES, ("local3", "local5")):
            for base in ("track", "fit"):
                yield ("F44", f"{shape} {mode} {base} vs {local}",
                       get(shape, "full", mode, base), get(shape, "full", mode, local))
    for target, mode in product(GAPS, MODES[:-1]):
        other = "start" if target == "centre" else "centre"
        for method in LOCAL_METHODS if mode == "original" else MASKS:
            for point in ("mid", "active") if target == "start" else ("mid",):
                yield ("F45", f"{target} burst {point} {mode} {method} overlap vs gap",
                       get(other, target, mode, method, point), get(target, target, mode, method, point))


def reach_pairs(data):
    pairs = [*product(("fit", "local5"), ("reach12", "reach8")), ("reach12", "reach8")]
    for shape in SHAPES:
        for mode, (ref, method) in product(MODES[:-1], pairs):
            targets = ("full", *GAPS) if shape in GAPS else ("full",)
            for target in targets:
                for point in ("mid", "active") if target == "start" else ("mid",):
                    base = data["test",shape,target,mode,ref][4][point][0]
                    other = data["test",shape,target,mode,method][4][point][0]
                    yield f"{shape} {target} {point} {mode} {ref} vs {method}", base, other


def analyse(root=ROOT):
    path = RESULTS/("reach-scores.csv" if root == REACH else "interruption-scores.csv")
    return dict(results(index(read(path), root), root))


if __name__ == "__main__":
    emit(("split", "neighbour", "target", "mode", "method", "n", "secondary_cut",
          "primary", "extra", "positive", "absent", "active_positive", "active_absent"),
         table(analyse(directory(include_reserve=False))))
