"""Frozen planner on new pulse periods and frequencies, same two backgrounds."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import sys

from experiments.fg_scores import pulse_match, read
from experiments.fg_trials import crowded, sources
from experiments.inject import tone, CLIENT
from experiments.pulse_window import ROOT, KEYS, PLANNER
from experiments.recordings import change, execute
from experiments.replay import fields

TRIALS = (("short", 0.425, 3741.5), ("long", 0.8, 3216.25))


def measure(source, data, period, hz):
    hits = []
    for index, r in enumerate(data, 1):
        if r.startswith(b"<pulse>"):
            row = fields(r)
            if pulse_match(source, row, period, hz):
                hits.append(index)
    return len(hits), sum(i <= 30 for i in hits)


def challenge(item, run):
    source, (label, period, hz) = item
    x, t = crowded(source)
    control = change(source.unit(source.encode(x), peaks=8), b"pulse_beams", 4)
    x += 0.30*tone(t, -hz)*((t/period) % 1 < 0.125)
    unit = change(source.unit(source.encode(x), peaks=8), b"pulse_beams", 4)
    result = []
    for mode, name, binary in (("stock", "longer", CLIENT), ("plan", "plan-longer", PLANNER)):
        absent = ROOT/source.key/"crowd"/name
        folder = ROOT/source.key/label/mode
        if run:
            execute(folder, unit, client=binary)
        if ((absent/"work_unit.sah").read_bytes() != control or
                (folder/"work_unit.sah").read_bytes() != unit):
            raise ValueError(f"Mismatched input in {folder} or {absent}")
        if mode == "plan" and "Radio Sky pulse window plan:" not in (folder/"stderr.txt").read_text():
            raise ValueError("Missing planner marker")
        matches, first = measure(source, read(folder)[0], period, hz)
        blank, _ = measure(source, read(absent)[0], period, hz)
        result.append((source.key, period, hz, mode, matches, first, blank))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "period_s", "offset_hz", "method", "matches", "first30", "absent"))
    work = [(s, trial) for s in sources() if s.key in KEYS[1:] for trial in TRIALS]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for group in pool.map(lambda item: challenge(item, args.run), work):
            writer.writerows(group)
