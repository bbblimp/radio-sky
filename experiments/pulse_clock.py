"""Compare a gated tone on, away from and without a simulated broadband pulse train."""

import argparse
import csv
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from experiments.field_scores import interval, read
from experiments.inject import DRIFT, N, tone
from experiments.recordings import Recording, execute
from experiments.replay import fields

PERIOD = 0.08943
DUTY = 0.125
OFFSET = 2351.69
SEEDS = (7401, 7402, 7403)
CASES = ("noise", "pulsar", "gated_alone", "aligned", "opposite", "continuous")


def waveforms(t, seed, amplitude=0.06):
    """Independent Gaussian sky and receiver voltages and a coherent test tone."""
    rng = np.random.default_rng(seed)
    phase = (t / PERIOD) % 1
    on = phase < DUTY
    off = (phase >= 0.5) & (phase < 0.5 + DUTY)

    def voltage():
        return rng.standard_normal(len(t)) + 1j*rng.standard_normal(len(t))

    noise = voltage()
    sky = noise + 1.2*on*voltage()
    carrier = amplitude*tone(t, -OFFSET, DRIFT)
    aligned = carrier*on/np.sqrt(on.mean())
    opposite = carrier*off/np.sqrt(off.mean())
    return dict(noise=noise, pulsar=sky, gated_alone=noise+aligned,
                aligned=sky+aligned, opposite=sky+opposite, continuous=sky+carrier)


def run(output, seed):
    source = Recording.load("data_channel")
    signals = waveforms(np.arange(N)/source.rate, seed)
    for case, samples in signals.items():
        folder = output / str(seed) / case
        data = source.encode(samples)
        execute(folder/"long", source.unit(data))
        execute(folder/"short", source.unit(data, cap=30))


def measure(source, rows):
    kinds, hits, near_period = Counter(), [], 0
    for i, row in enumerate(rows, 1):
        kind = row[1:row.index(b">")]
        values = fields(row)
        kinds[kind] += 1
        span = interval(source, kind, values, False)
        if span and span[0] < OFFSET < span[1]:
            hits.append(i)
        if kind in (b"pulse", b"triplet") and abs(float(values[b"period"])/PERIOD - 1) <= 0.01:
            near_period += 1
    return [len(rows), *(kinds[k] for k in (b"spike", b"gaussian", b"pulse", b"triplet", b"autocorr")),
            near_period, len(hits), min(hits, default="")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("out/pulse-clock"))
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.run:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(lambda seed: run(args.output, seed), SEEDS))
    source = Recording.load("data_channel")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("seed", "case", "cap", "reports", "spikes", "gaussians", "pulses", "triplets",
                     "autocorr", "within_1pct_period", "track_matches", "first_match", "overflow"))
    for seed in SEEDS:
        for case in CASES:
            folder = args.output/str(seed)/case
            for mode, cap in [("long", 300000), ("short", 30)]:
                path = folder/mode
                rows, _ = read(path)
                overflow = "result_overflow" in (path/"stderr.txt").read_text()
                if mode == "long":
                    prefix = rows[:30]
                elif rows != prefix:
                    print(f"Check prefix differences in {folder}", file=sys.stderr)
                writer.writerow((seed, case, cap, *measure(source, rows), int(overflow)))


if __name__ == "__main__":
    main()
