"""Summarise paired gains and losses. Counts apply only to each listed test set."""

import csv
from pathlib import Path
import sys

from experiments.field_trials import TARGETS

RESULTS = Path("results")


def load(name):
    with (RESULTS/(name+".csv")).open() as source:
        return list(csv.DictReader(source))


def row(finding, comparison, kind, n, earlier, later, gain, loss):
    if (later-earlier != gain-loss or not 0 <= earlier-loss <= n or
            min(n-earlier-gain, gain, loss, earlier, later) < 0):
        raise ValueError("Inconsistent paired counts")
    # Archive estimates require a representative sample for this finding.
    return (finding, comparison, kind, n, n-earlier, n-later, gain, loss, gain-loss,
            round((gain-loss)*100/n, 3), "unestimated")


def paired(finding, name, pairs):
    changes = [(int(a) > 0, int(b) > 0) for a, b in pairs]
    return row(finding, name, "selected injections", len(changes),
               sum(a for a,b in changes), sum(b for a,b in changes),
               sum(b and not a for a,b in changes), sum(a and not b for a,b in changes))


def comparisons():
    yield paired("F03", "first30 vs 10 Hz", [(r["first30"], r["diverse10"])
                 for r in load("offsets") if r["case"] == "both"])
    for length in [30, 60]:
        group = [r for r in load("search-windows") if int(r["duration_s"]) == length]
        def total(k):
            return sum(round(float(r[k])*int(r["injections"])) for r in group)
        yield row("F04", f"localised {length}s separate vs joined", "simulated injections",
                  sum(int(r["injections"]) for r in group), total("separate_localised"),
                  total("joined_localised"), sum(int(r["localised_joined_only"]) for r in group),
                  sum(int(r["localised_separate_only"]) for r in group))
    matrix = {(r["source"], r["case"], r["mode"]): r for r in load("fields")}
    keys = [(s,c) for s,c,m in matrix if c in TARGETS and m == "one"]
    yield paired("F07", "one vs four peaks", [(matrix[s,c,"one"]["matches"],
                 matrix[s,c,"four"]["matches"]) for s,c in keys])
    yield paired("F07", "chronological vs grouped", [(matrix[s,c,"four"]["filtered_chrono"],
                 matrix[s,c,"four"]["filtered_grouped"]) for s,c in keys])
    clock = {(r["case"], r["seed"], r["cap"]): r["track_matches"] for r in load("pulse-clock")}
    for case in ["aligned", "opposite", "continuous"]:
        yield paired("F08", f"{case} first30 vs full", [(clock[c,s,"30"], clock[c,s,"300000"])
                     for c,s,k in clock if c == case and k == "30"])
    bank = {(r["case"], r["method"]): r for r in load("combined-clock")}
    for case in ["aligned", "opposite", "continuous"]:
        r = bank[case, "combined"]
        yield row("F09", f"{case} whole vs combined", "simulated injections", int(r["trials"]),
                  int(bank[case,"whole"]["accepted"]), int(r["accepted"]),
                  int(r["only_method"]), int(r["only_whole"]))
    yield paired("F10", "with vs without steady tone", [(matrix[s,c,"one"]["first30"],
                 matrix[s,"target","one"]["first30"]) for s,c in keys if c == "pair"])
    offsets = load("new-offsets")
    yield paired("F11", "first30 vs spread", [(r["first30"], r["spread"]) for r in offsets])
    for band in ("near","wide"):
        yield paired("F11", f"{band} grouped vs spread", [(r["grouped"], r["spread"])
                     for r in offsets if r["band"] == band])


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("finding","comparison","population","n","baseline_misses","alternative_misses",
                     "gained","lost","net_gain","net_percentage_points","archive_misses"))
    writer.writerows(comparisons())
