"""F25. Test the published low-drift rule in isolation on paired F20/F22 reports."""

from concurrent.futures import ProcessPoolExecutor
import csv
import sys

from experiments import grid_check, overlap_trials
from experiments.fg_trials import sources
from experiments.overlap_scores import read, score, select
from experiments.recordings import Recording

METHODS = ("full", "spread", "overlap", "merged")


def flagged(kind, record):
    return (kind in (b"spike", b"gaussian") and int(record[b"fft_len"]) > 32768
            and abs(float(record[b"chirp_rate"])) < .086)


def track(source, events, target):
    matches = removed = 0
    for kind, r in events:
        if kind not in (b"spike", b"gaussian"):
            continue
        if score(source, [(kind, r)], *target[:3])[0]:
            matches += 1
            removed += flagged(kind, r)
    return matches, matches - removed


def replay(job):
    source, trial = job
    if trial is None:
        label = "present"
        root = overlap_trials.OUTPUT/source.key
        target = overlap_trials.design(source.key)
        inputs = overlap_trials.challenge(source)
    else:
        label = f"pg{trial}"
        root = grid_check.ROOT/source.key/str(trial)
        target = grid_check.design(source.key, trial)
        inputs = grid_check.challenge(source, trial)
    counts = {}
    for arm, data in inputs:
        path = root/arm
        if (path/"work_unit.sah").read_bytes() != source.unit(data, peaks=8):
            raise ValueError(f"Input changed in {path}")
        events, _ = select(source, read(path)[0], include_full=True)
        for method in METHODS:
            counts[arm, method] = track(source, events[0, method][1], target)
    return [(source.key, label, method, *counts["present", method], *counts["absent", method])
            for method in METHODS]


def study():
    prior = {}
    for name in ("overlap-scores", "grid-check"):
        with open(f"results/{name}.csv") as f:
            for row in csv.DictReader(f):
                if row["origin"] == "0":
                    prior[row["source"], row["case"], row["method"]] = int(row["matches"]), int(row["absent"])
    jobs = [(s, None) for s in sources()] + [(Recording.load(k), i) for k in grid_check.PG for i in range(3)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        for group in pool.map(replay, jobs):
            for key, case, mode, before, after, blank, clean in group:
                if mode != "full" and prior[key, case, mode] != (before, blank):
                    raise ValueError(f"Baseline changed in {key} {case} {mode}")
                yield (key, case, mode, before, after, blank, clean, int(before > 0 and blank == 0),
                       int(after > 0 and clean == 0))


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("source", "case", "method", "matches", "remaining", "absent", "absent_remaining",
                  "before_positive", "after_positive"))
    out.writerows(study())
