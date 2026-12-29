"""Summarise the recorded-background tests from small published CSVs only."""

from collections import Counter
import csv
from pathlib import Path
from statistics import mean, median

from experiments.field_trials import CASES, TARGETS
from experiments.recordings import HASHES
from experiments.priority_check import BANDS, POSITIONS

STAGES = ("matches", "first30", "diverse10", "filtered_chrono", "filtered_priority", "filtered_grouped")


def read(file):
    with (Path("results")/file).open() as handle:
        return list(csv.DictReader(handle))


def counts(rows):
    return [sum(int(r[key]) > 0 for r in rows) for key in STAGES]


def costs(rows):
    return [round(median(float(r[k]) for r in rows), 3)
            for k in ("cpu_s", "wall_s", "peak_kib", "result_bytes")]


def validate(rows, trials):
    cases = [(k, c, m) for k in HASHES for c in CASES for m in ("one", "four")]
    cases += [(k, "pair", "stop") for k in HASHES]
    if Counter((r["source"], r["case"], r["mode"]) for r in rows) != Counter(cases):
        raise ValueError("Incomplete or duplicate field results")
    for peaks, table in trials.items():
        expected = [(k, p, c, peaks) for k in BANDS for p in POSITIONS
                    for c in ("target", "target_only", "control")]
        if Counter((r["source"], r["position"], r["case"], int(r["peaks"]))
                   for r in table) != Counter(expected):
            raise ValueError("Incomplete or duplicate follow-up")
    for r in rows + trials[4] + trials[8]:
        if not (0 <= int(r["matches"]) <= int(r["records"]) < 300000):
            raise ValueError("Incomplete count")
        if not (int(r["filtered_grouped"]) <= int(r["diverse10"]) <= min(30, int(r["matches"]))):
            raise ValueError("Inconsistent retention")
    for a, b in zip(trials[4], trials[8]):
        if any(a[k] != b[k] for k in ("position", "source", "seed", "case", "offset_hz", "amplitude")):
            raise ValueError("Unpaired follow-up")


def main():
    rows = read("fields.csv")
    trials = {4: read("priority.csv"), 8: read("priority8.csv")}
    validate(rows, trials)
    print("Cases with a match:", *STAGES)
    for mode in ("one", "four"):
        group = [r for r in rows if r["mode"] == mode]
        yes = [r for r in group if r["case"] in TARGETS]
        no = [r for r in group if r["case"] not in TARGETS]
        for case in TARGETS:
            print(mode, case, counts([r for r in yes if r["case"] == case]))
        print(mode, "all targets", counts(yes), "no target", counts(no))
        print("Mean control coverage after filtering, first and grouped (%)",
              [round(100*mean(float(r[key]) for r in no), 4)
               for key in ("covered_filtered_first", "covered_filtered_grouped")])
    print("Median pair cost: CPU s, elapsed s, peak KiB, raw output bytes")
    for mode in ("stop", "one", "four"):
        print(mode, costs([r for r in rows if r["case"] == "pair" and r["mode"] == mode]))
    for peaks, table in trials.items():
        for case in ("target_only", "target", "control"):
            group = [r for r in table if r["case"] == case]
            print(peaks, case, counts(group), "cost", costs(group))


if __name__ == "__main__":
    main()
