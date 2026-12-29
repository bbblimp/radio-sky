"""Fresh, paired challenge after freezing the reporting rules on earlier examples."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import sys

import numpy as np

from experiments.client_lab import run
from experiments.field_scores import analyse, read
from experiments.field_trials import CROWD
from experiments.inject import DRIFT, N, tone
from experiments.recordings import HASHES, Recording, change, execute

GAPS = {"near": (10, 50), "wide": (60, 250)}


def placements(key):
    rng = np.random.default_rng([90923, list(HASHES).index(key)])
    for band, limits in GAPS.items():
        for index in range(3):
            yield band, index, rng.uniform(*limits), rng.uniform(0.035, 0.08)


def pair(folder, source, x):
    data = source.encode(x)
    execute(folder/"full", source.unit(data, peaks=8))
    run(folder/"spread", source.unit(data, cap=30, peaks=8), "spread")


def generate(root, key):
    source = Recording.load(key)
    t = np.arange(N)/source.rate
    x = source.restore(9010+list(HASHES).index(key))
    for hz, drift in CROWD:
        x += 0.16*tone(t, -hz, drift)
    pair(root/key/"control", source, x)
    for band, index, gap, amplitude in placements(key):
        target = amplitude*tone(t, -CROWD[1][0]-gap, DRIFT)
        pair(root/key/f"{band}{index}", source, x+target)


def checked(folder):
    full, _ = read(folder/"full")
    reduced, _ = read(folder/"spread")
    unit = (folder/"full"/"work_unit.sah").read_bytes()
    if change(unit, b"max_signals", 30) != (folder/"spread"/"work_unit.sah").read_bytes():
        raise ValueError(f"Input mismatch in {folder}")
    marker = f"Radio Sky examined {len(full)} reports and kept {min(30, len(full))}."
    if len(reduced) != min(30, len(full)) or marker not in (folder/"spread"/"stderr.txt").read_text():
        raise ValueError(f"Unexpected count in {folder}")
    return full, reduced


def compare(root, key):
    source = Recording.load(key)
    control, negative = checked(root/key/"control")
    for band, index, gap, amp in placements(key):
        folder = root/key/f"{band}{index}"
        all_rows, reduced = checked(folder)
        offset = CROWD[1][0]+gap
        full = analyse(source, all_rows, False, offset)
        spread = analyse(source, reduced, False, offset)
        absent = analyse(source, control, False, offset)
        absent_spread = analyse(source, negative, False, offset)
        first = spread["first_match"]
        spike_rank = ""
        if first and reduced[first-1].startswith(b"<spike>"):
            spike_rank = sum(r.startswith(b"<spike>") for r in reduced[:first])
        yield dict(source=key, band=band, trial=index, gap=round(gap, 5), amplitude=round(amp, 6),
                   full=full["matches"], first30=full["filtered_first"],
                   grouped=full["filtered_grouped"], spread=spread["filtered_first"],
                   absent_full=absent["matches"], absent_grouped=absent["filtered_grouped"],
                   absent_spread=absent_spread["filtered_first"], before_counts=spread["matches"],
                   first_spike_rank=spike_rank, initial_matches=full["first30"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("out/new-offsets"))
    args = parser.parse_args()
    if args.run:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(lambda key: generate(args.output, key), HASHES))
    writer = None
    for key in HASHES:
        for row in compare(args.output, key):
            if writer is None:
                writer = csv.DictWriter(sys.stdout, row.keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerow(row)


if __name__ == "__main__":
    main()
