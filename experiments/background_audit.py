"""F60. Retrospective comparison to the strongest peak before injection."""

from experiments.interruption_analysis import matches
from experiments.mixture import KEYS, calibrate, expected, index, outcomes, training
from experiments.refinement_scores import RESULTS, emit, read

SOURCES = tuple(k for k in KEYS if k not in training())
HEADER = ("ratio", "target", "policy", "source", "n", "extras", "same", "next", "positive",
          "gained", "lost")


def veto(rule, originals, offset):
    """The unmodified peak is available only in this controlled experiment."""
    def choose(row):
        branch = rule(row)
        if not branch:
            return None
        k = SOURCES[(SOURCES.index(row["source"])+offset) % len(SOURCES)]
        original = originals[k, -1]
        location = {"centre": original["primary_bin"], "rate": original["primary_rate"]}
        return None if matches(row, location, branch, 0., 0.) else branch
    return choose


def study():
    rows = read(RESULTS/"mixture-scores.csv")
    groups = index(rows, expected())
    rules = calibrate([r for r in rows if r["source"] in training()])
    test = {key: {k: r for k, r in group.items() if k[0] in SOURCES}
            for key, group in groups.items() if key[2] in ("none", "full")}
    original = test[0, "none", "none", 0]
    policies = {(name, mode): (rule if offset is None else veto(rule, original, offset))
                for name, rule in rules.items() for mode, offset in (("all", None), ("same", 0), ("next", 1))}
    result = {}
    for (ratio, shape, target, _, _, (name, mode)), sets in outcomes(test, policies):
        if not ratio:
            continue
        keys = sets[0], sets[2] | sets[3], sets[4]
        merged = result.setdefault((ratio, target, name, mode), (set(), set(), set()))
        for dest, source in zip(merged, keys):
            dest.update((s, j, shape) for s, j in source)
    return result


def summary(data):
    for (ratio, target, name, mode), (group, extras, hits) in data.items():
        if mode != "all":
            continue
        _, remain, after = data[ratio, target, name, "same"]
        other = data[ratio, target, name, "next"][1]
        for src in ("all", *SOURCES):
            def count(keys):
                return len(keys) if src == "all" else sum(k[0] == src for k in keys)
            positive = (count(hits), count(after-hits), count(hits-after)) if target == "full" else ("",)*3
            yield (ratio, target, name, src, count(group), count(extras), count(extras-remain),
                   count(extras-other), *positive)


def comparisons(data):
    for (ratio, target, name, mode), (group, extras, hits) in data.items():
        if mode == "all" and target == "full":
            after = data[ratio, target, name, "same"][2]
            yield f"{ratio}x {name} vs setting aside background matches", len(group), hits, after


if __name__ == "__main__":
    emit(HEADER, summary(study()))
