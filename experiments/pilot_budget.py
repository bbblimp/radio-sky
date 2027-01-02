"""First checkpoint. Reuse F74 timers and unmodified inputs to scope a selective replay."""

import argparse
from math import isfinite
from statistics import median

from experiments.blind_inputs import PG, ROOT
from experiments.blind_measure import inputs
from experiments.fg_trials import KEYS as FG
from experiments.older_inputs import KEYS as TW
from experiments.refinement_scores import RESULTS, emit, peak, read
from experiments.shortcut import branch
from experiments.switch import rules
from experiments.third_slot import FIELDS, extract, trigger

STAGES = ("primary", "measurement", "reach8", "reach12", "third")
HEADER = ("id", *(s+"_ms" for s in STAGES))


def original_scores():
    """One existing unmodified primary per workunit, using only the GPU rows for PG."""
    groups = [
        (FG, ((r["source"], r["fine_score"]) for r in read(RESULTS/"drift-fg.csv")
              if r["case"] == "original")),
        (PG, ((r["source"], r["fine_score"]) for r in read(RESULTS/"refinement-parity.csv")
              if r["case"] == "original" and r["method"] == "gpu")),
        (TW, ((r["source"], r["primary_score"]) for r in read(RESULTS/"transfer-scores.csv")
              if r["placement"] == "-1" and r["target"] == r["neighbour"] == "none")),
    ]
    scores = {}
    for keys, rows in groups:
        pairs = list(rows)
        if sorted(k for k, v in pairs) != sorted(keys):
            raise ValueError("Missing or repeated original")
        scores.update((k, float(v)) for k, v in pairs)
    if any(not 0 < v < float("inf") for v in scores.values()):
        raise ValueError("Invalid original score")
    return scores


def timers():
    """Validate the local plain-third run against the saved winners before retaining times."""
    rows = [a for a, b in inputs()]
    extra = {x[0]: peak(dict(zip(FIELDS, x)), "fine") for x in extract(ROOT, rows, "plain-third")}
    scan = iter(read(ROOT/"plain-third.csv"))
    masks = iter(read(ROOT/"plain-third-estimates.csv"))
    for r in rows:
        above = bool(r["third_score"])
        if above and extra[r["id"]] != (float(r["third_rate"]), int(r["third_bin"]), float(r["third_score"])):
            raise ValueError("Third peak differs")
        # All F74 fixtures contain a strong foreground and ran both secondary filters.
        stages = STAGES if above else STAGES[:-1]
        times = {}
        for s in stages:
            w = next(masks if s == "measurement" else scan)
            if w["id"] != r["id"] or w.get("method", "measurement") != s:
                raise ValueError("Unexpected timer order")
            times[s] = w["ms"]
        yield r["id"], *(times.get(s, "") for s in STAGES)
    if next(scan, None) or next(masks, None):
        raise ValueError("Surplus timers")


def costs(log):
    pairs, rule = inputs(), rules()
    if len(log) != len(pairs):
        raise ValueError("Incomplete timing table")
    initial, avoidable, extra = [], [], []
    for (r, _), t in zip(pairs, log):
        if r["id"] != t["id"] or bool(trigger(r, rule)) != bool(t["third_ms"]):
            raise ValueError("Wrong input or trigger")
        values = [float(t[k]) for k in HEADER[1:-1]]
        if t["third_ms"]:
            extra.append(float(t["third_ms"]))
        initial.extend(values)
        if branch(r, rule.cuts, rule.primary) in ("accepted8", "redundant"):
            avoidable.append(float(t["reach12_ms"]))
    if any(not isfinite(v) or v <= 0 for v in initial+extra):
        raise ValueError("Invalid duration")
    return initial, avoidable, extra


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extract", action="store_true", help="Use the existing local F74 GPU logs")
    if parser.parse_args().extract:
        emit(HEADER, timers())
    else:
        scores = original_scores()
        cut = rules().primary
        print(len(scores), "originals,", sum(v > cut for v in scores.values()),
              "above the primary cut. Maximum", max(scores.values()))
        initial, avoidable, extra = costs(read(RESULTS/"pilot-timing.csv"))
        print(f"Logged baseline {sum(initial)/1000:.3f} s. Third search {len(extra)} calls,"
              f" {median(extra):.3f} ms median, {sum(extra)/1000:.3f} s total"
              f" (+{100*sum(extra)/sum(initial):.2f}%).")
        print(f"F54 would skip {len(avoidable)} calls totalling {sum(avoidable)/1000:.3f} s."
              f" Estimated third-search overhead on that baseline"
              f" {100*sum(extra)/(sum(initial)-sum(avoidable)):.2f}%.")
