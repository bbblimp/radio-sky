"""F65. Keep pair alerts fixed and test evidence required to change their locations."""

import numpy as np

from experiments.refinement_scores import RESULTS, emit, read
from experiments.third_scores import BLOCKS, GROUPS, cases, cut, parse, trajectory

METHODS = ("pair", "always", "power", "improvement")
HEADER = ("case", "method", "triple", "pair_cut", "support_cut", "improvement_cut",
          "n", "alerts", "changed", "supported", "pair", "wrong_pair", "miss",
          "gain", "loss", "coincidence", "position", "triple_hit", "false_support_good_pair")


def improvement(base, prediction):
    # Compare total power at the new choice with that at the blind extrapolation.
    return prediction[0]-(base[0]+base[4])


def choose(method, base, prediction, power_cut, delta_cut):
    if method == "pair":
        return base
    if method == "always":
        return prediction
    if method == "power":
        change = prediction[4] > power_cut
    elif method == "improvement":
        change = improvement(base, prediction) > delta_cut
    else:
        raise ValueError("Unknown guard")
    return np.where(change, prediction, base)


def limits(data):
    absent = data["train", "missing", "pair"]
    proposed = data["train", "missing", "predict"]
    differences = improvement(absent, proposed)
    if len(differences) != 2*BLOCKS:
        raise ValueError("Incomplete calibration")
    return cut(data["train", "pulse", "pair"][0]), cut(proposed[4]), np.sort(differences)[-5]


def study(data):
    floor, power, delta = limits(data)
    for case in cases(2, True):
        a, d, c = np.concatenate([trajectory(i, case, True) for i in (2, 3)], axis=1)
        base = data["test", case, "pair"]
        alerts = base[0] > floor
        ctrl = "slip_pulse" if case == "slip" else "pulse"

        def match(x):
            return (abs(x[1]-a) <= .5) & (abs(x[2]-a-d) <= .5)

        def selected(label, method):
            return choose(method, data["test", label, "pair"], data["test", label, "predict"],
                          power, delta)

        # Exclude the same pulse coincidences for all four choices.
        absent = (data["test", ctrl, "pair"][0] > floor) & np.logical_or.reduce(
            [match(selected(ctrl, m)) for m in METHODS])
        baseline = alerts & match(base) & ~absent
        for method in METHODS:
            x = selected(case, method)
            changed = alerts & (x[1:3] != base[1:3]).any(axis=0)
            supported = alerts & (x[4] > power)
            metrics = dict(alerts=alerts, changed=changed, supported=supported)
            if not case.endswith("pulse"):
                pair = alerts & match(x) & ~absent
                metrics.update(pair=pair, wrong_pair=alerts & ~match(x), miss=~pair,
                               gain=pair & ~baseline, loss=baseline & ~pair, coincidence=absent)
                if case == "missing":
                    metrics.update(false_support_good_pair=pair & supported)
                else:
                    correct = pair & (abs(x[3]-c) <= .5)
                    metrics.update(position=correct, triple_hit=correct & supported)
            yield (case, method), ((floor, power, delta), metrics)


def results():
    return dict(study(parse(read(RESULTS/"guard-scores.csv"), guard=True)))


def summary(data):
    for key, (cuts, metrics) in data.items():
        for triple, part in GROUPS.items():
            values = [int(metrics[k][part].sum()) if k in metrics else "" for k in HEADER[7:]]
            yield *key, triple, *cuts, len(metrics["alerts"][part]), *values


def comparisons(data):
    for (case, method), (_, metrics) in data.items():
        if case.endswith("pulse") or method == "pair":
            continue
        for ref in (("pair",) if method == "always" else ("pair", "always")):
            before = data[case, ref][1]
            for name in (("pair",) if case == "missing" else ("pair", "triple_hit")):
                yield (f"{case} {name} recovery, {ref} vs {method}", 2*BLOCKS,
                       set(np.flatnonzero(before[name])), set(np.flatnonzero(metrics[name])))


if __name__ == "__main__":
    emit(HEADER, summary(results()))
