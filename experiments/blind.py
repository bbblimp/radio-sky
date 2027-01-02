"""F74. Joint timing and track recovery on PG backgrounds with frozen decisions."""

from collections import defaultdict

from experiments.blind_inputs import draw, expected
from experiments.blind_measure import MASKS, inputs
from experiments.displaced import choose, validate_metrics
from experiments.interruption_analysis import matches
from experiments.refinement_scores import RESULTS, emit, read
from experiments.switch import rules
from experiments.third_slot import trigger
from experiments.track_inputs import WIDTH
from experiments.transfer import index

POLICIES = (*MASKS, "five")
BASE = ("original", 2)
COUNTS = ("n", "controls", "secondary_ctrl", "third_ctrl", "control_searches",
          "third_searches", "third_reports", "excluded", "reported", "frequency_only",
          "mid", "known", "joint")
HEADER = ("source", "arm", "span", "policy", "slots", *COUNTS, "gain", "loss")


def reports(r, t, rule):
    """Return (method, time) for accepted non-primary peaks in slot order."""
    peaks = rule.reports(r)
    second = peaks[1] if len(peaks) == 2 else None
    third = bool(trigger(r, rule))
    if any(bool(r["third_"+field]) != third for field in ("rate", "bin", "score")):
        raise ValueError("Changed third trigger")
    if third and not (0 < float(r["third_score"]) < float("inf")
                      and 0 <= int(r["third_bin"]) < 65536 and abs(float(r["third_rate"])) <= .2):
        raise ValueError("Invalid third peak")
    selected = []
    for label, method in (("second", second), ("third", "third" if third else None)):
        stamp = t[r["mask"]+"_"+label+"_time"]
        if bool(stamp) != bool(method) or stamp and float(stamp) not in range(1, 16):
            raise ValueError("Inconsistent timing")
        if method and (label == "second" or float(r["third_score"]) > rule.cuts[0]):
            selected.append((method, float(stamp)))
    return selected


def hits(row, selected, target, p):
    mid = known = joint = False
    for method, time in selected:
        mid |= matches(row, target, method, 0., 0.)
        match = matches(row, target, method, 0., p.time)
        known |= match
        joint |= match and abs(time-p.centre) <= 1
    return mid, known, joint


def near_frequency(row, method, target, time):
    """Diagnostic only. Ignore drift tolerance but propagate both tracks to the true time."""
    drift = float(row[method+"_rate"])-float(target["rate"])
    offset = int(row[method+"_bin"])-float(target["centre"])
    return abs(offset+time*drift/WIDTH) <= .5


def study():
    pairs = inputs()
    times = read(RESULTS/"blind-times.csv")
    validate_metrics(times, len(pairs))
    cases, rule = expected(), rules()
    for pair, t in zip(pairs, times):
        for r in pair:
            r["selected"] = reports(r, t, rule)
    groups = {method: index([pair[MASKS.index(choose(t, method))]
                             for pair, t in zip(pairs, times)], cases) for method in POLICIES}
    results = defaultdict(lambda: defaultdict(set))
    for label, group in groups["original"].items():
        ratio, arm, target, span = label
        if not span:
            continue
        for key, row in group.items():
            p = draw(*key)
            controls = {m: g[ratio, arm, "none", 0][key] for m, g in groups.items()}
            exclude = any(any(hits(c, c["selected"], row, p)[:2]) for c in controls.values())
            for policy, g in groups.items():
                ctrl, r = controls[policy], g[label][key]
                for slots in (2, 3):
                    peaks = r["selected"][:slots-1]
                    mid, known, joint = hits(r, peaks, row, p)
                    near = any(near_frequency(r, m, row, p.time) for m, _ in peaks)
                    for source in ("all", p.key):
                        for name in ("all", arm):
                            for duration in ("all", span):
                                d = results[source, name, duration, policy, slots]
                                d["n"].add(r["id"])
                                d["controls"].add(ctrl["id"])
                                if ctrl["selected"]:
                                    d["secondary_ctrl"].add(ctrl["id"])
                                if slots == 3 and len(ctrl["selected"]) == 2:
                                    d["third_ctrl"].add(ctrl["id"])
                                if slots == 3 and ctrl["third_score"]:
                                    d["control_searches"].add(ctrl["id"])
                                if slots == 3 and r["third_score"]:
                                    d["third_searches"].add(r["id"])
                                if len(peaks) == 2:
                                    d["third_reports"].add(r["id"])
                                if exclude:
                                    d["excluded"].add(r["id"])
                                    continue
                                for field, success in (("reported", peaks), ("frequency_only", near),
                                                       ("mid", mid), ("known", known), ("joint", joint)):
                                    if success:
                                        d[field].add(r["id"])
    return results


def summary(data):
    for key, counts in data.items():
        a, b = data[key[:3]+BASE]["joint"], counts["joint"]
        yield (*key, *(len(counts[k]) for k in COUNTS), len(b-a), len(a-b))


def comparisons(data):
    for (source, arm, span, m, slots), counts in data.items():
        if (m, slots) == BASE or source != "all" and arm != "all":
            continue
        refs = [BASE] + ([(m, 2)] if slots == 3 and m != "original" else [])
        for ref in refs:
            yield (f"{source} {arm} {span} segments {ref[0]} {ref[1]} vs {m} {slots} joint",
                   len(counts["n"]), data[(source, arm, span, *ref)]["joint"], counts["joint"])


if __name__ == "__main__":
    emit(HEADER, summary(study()))
