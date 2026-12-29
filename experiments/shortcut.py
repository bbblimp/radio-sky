"""F54. Verify a streamed, early-exit GPU replay against both stored F50 winners."""

import argparse
from math import isfinite
from statistics import median

from experiments.drift_search import N, SAMPLE_RATE
from experiments.interruption_analysis import score
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, check, emit, peak, read
from experiments.shared_slot import select
from experiments.transfer import index
from experiments.transfer_scores import ROOT, frozen

HEADER = ("id", "branch", "primary_rate", "primary_bin", "primary_score", "primary_ms",
          "secondary_rate", "secondary_bin", "secondary_score", "secondary_ms")


def branch(r, cuts, primary):
    if score(r, "primary") <= primary:
        return "quiet"
    method = select(r, cuts)
    if method == "reach8":
        return "accepted8"
    a, b = int(r["active8"]), int(r["active12"])
    if b & ~a or not 0 <= b <= a < 65536 or cuts[1] < cuts[0]:
        raise ValueError("Invalid shortcut assumptions")
    if a == b or a.bit_count() < 4:
        if method:
            raise ValueError("An apparently redundant pass has a winner")
        return "redundant"
    return "accepted12" if method else "declined"


def replay():
    cuts = frozen()["shared"]
    if tuple(map(float, (ROOT/"cuts.txt").read_text().split())) != cuts:
        raise ValueError("Stale shared thresholds")
    scan = iter(read(ROOT/"shared.csv"))
    choices = iter(read(ROOT/"branches.csv"))
    for i, old in enumerate(read(RESULTS/"transfer-scores.csv")):
        r = next(scan, None)
        if not r or int(r["id"]) != i or r["method"] != "primary":
            raise ValueError(f"Missing primary {i}")
        check(r)
        name, cost, other = "quiet", 0, ("", "", "")
        if old["active8"]:
            decision = next(choices, None)
            if not decision or int(decision["id"]) != i:
                raise ValueError(f"Missing branch {i}")
            name, cost = decision["branch"], decision["secondary_ms"]
            if name.startswith("accepted"):
                second = next(scan, None)
                if not second or int(second["id"]) != i or second["method"] != name.replace("accepted", "reach"):
                    raise ValueError(f"Missing secondary {i}")
                check(second)
                other = peak(second, "fine")
        yield dict(zip(HEADER, (i, name, *peak(r, "fine"), r["ms"], *other, cost)))
    if next(scan, None) or next(choices, None):
        raise ValueError("Unexpected additional report")


def verify(rows):
    baseline = read(RESULTS/"transfer-scores.csv")
    index(baseline)
    if len(rows) != len(baseline):
        raise ValueError("Missing shortcuts")
    cuts, primary = frozen()["shared"], threshold()
    for r, old in zip(rows, baseline):
        if str(r["id"]) != old["id"] or r["branch"] != branch(old, cuts, primary):
            raise ValueError(f"Branch changed at {old['id']}")
        for prefix, method in (("primary", "primary"), ("secondary", select(old, cuts))):
            for k in ("rate", "bin", "score"):
                value = r[prefix+"_"+k]
                if (method is None and value != "") or (method and float(value) != float(old[method+"_"+k])):
                    raise ValueError(f"Peak changed at {old['id']}")
        a, b = float(r["primary_ms"]), float(r["secondary_ms"])
        if not isfinite(a+b) or a <= 0 or b < 0 or (b == 0) != (r["branch"] == "quiet"):
            raise ValueError("Invalid timing")


def times(rows):
    for name in ("quiet", "accepted8", "redundant", "accepted12", "declined", "triggered", "all"):
        values = [float(r["primary_ms"])+float(r["secondary_ms"]) for r in rows
                  if r["branch"] == name or name == "all" or name == "triggered" and r["branch"] != "quiet"]
        if values:
            yield (name, len(values), round(median(values), 6), round(sum(values), 3),
                   round(sum(values)/len(values)*3.6*SAMPLE_RATE/N, 6))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cuts", action="store_true")
    parser.add_argument("--summary", action="store_true")
    args = parser.parse_args()
    if args.cuts:
        print(*frozen()["shared"])
    else:
        rows = read(RESULTS/"shortcut.csv") if args.summary else list(replay())
        verify(rows)
        if args.summary:
            emit(("branch", "n", "median_ms", "total_ms", "seconds_per_input_hour"), times(rows))
        else:
            emit(HEADER, (r.values() for r in rows))
