"""Test fixed reporting rules at fresh frequencies, strengths and separations."""

import argparse
import csv
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
import sys

import numpy as np

from experiments.inject import CLIENT, DRIFT, N, RATE, pack, tone, workunit
from experiments.retention import diverse, read_detections

SEEDS = range(3100, 3116)
CASES = ("target", "both", "interference")
CAP = 300000


def parameters(seed):
    """One of four separations crossed with one of four target amplitudes."""
    rng = np.random.default_rng(seed)
    lo, hi = [(15, 24), (35, 55), (90, 140), (650, 1100)][seed % 4]
    return rng.uniform(1900, 3900), rng.uniform(lo, hi), 0.045 + 0.01*((seed-3100)//4)


def run(directory, seed):
    hz, separation, amplitude = parameters(seed)
    rng = np.random.default_rng([seed, 1])
    t = np.arange(N) / RATE
    noise = rng.standard_normal(N) + 1j*rng.standard_normal(N)
    target = amplitude * tone(t, hz, DRIFT)
    steady = 0.25 * tone(t, hz-separation)
    for case in CASES:
        samples = noise.copy()
        if case != "interference":
            samples += target
        if case != "target":
            samples += steady
        folder = directory / str(seed) / case
        folder.mkdir(parents=True, exist_ok=False)
        (folder / "work_unit.sah").write_bytes(workunit(pack(samples), CAP))
        subprocess.run([CLIENT, "-standalone", "-v", "0"], cwd=folder, check=True, timeout=180)
        print(seed, case, file=sys.stderr, flush=True)


def count_filter(indices, kinds):
    """Emulate the two nonzero per-type caps in the Voyager standard header."""
    seen = Counter()
    for index in indices:
        kind = kinds[index-1]
        seen[kind] += 1
        if kind not in (b"spike", b"autocorr") or seen[kind] <= 8:
            yield index


def score(folder, hz):
    hits, frequencies, kinds = read_detections(folder / "result.sah", hz)
    if len(frequencies) >= CAP:
        raise ValueError(f"Truncated run in {folder}")
    first = list(range(1, min(len(frequencies), 30)+1))
    wide = list(diverse(frequencies, width=100))
    narrow = list(diverse(frequencies, width=10))
    # Count-filter both the original time order and the first-per-group order.
    options = (first, wide, narrow, count_filter(first, kinds),
               count_filter(sorted(narrow), kinds), count_filter(narrow, kinds))
    return len(frequencies), len(hits), *(len(hits.intersection(indices)) for indices in options)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("out/offsets"))
    parser.add_argument("--run", action="store_true", help="Run the client before scoring")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.run:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(lambda seed: run(args.output, seed), SEEDS))
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("seed", "case", "target_hz", "gap_hz", "amplitude", "records", "matches",
                     "first30", "diverse100", "diverse10", "filtered_first30",
                     "filtered_chronological10", "filtered_priority10"))
    for seed in SEEDS:
        hz, gap, amp = parameters(seed)
        for case in CASES:
            writer.writerow((seed, case, f"{hz:.6f}", f"{gap:.6f}", f"{amp:.3f}",
                             *score(args.output / str(seed) / case, hz)))


if __name__ == "__main__":
    main()
