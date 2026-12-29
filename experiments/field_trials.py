"""Prepare matched injections on six recorded SETI@home sample streams."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from experiments.inject import DRIFT, N, tone
from experiments.recordings import HASHES, LIMIT, Recording, execute

OUTPUT = Path("out/fields")
CASES = ("original", "target", "steady", "pair", "burst", "crowd", "crowd_target")
TARGETS = ("target", "pair", "burst", "crowd_target")
# Positive received frequency offsets correspond to negative complex frequencies.
OFFSETS = dict(zip(HASHES, (2221.31, 2674.17, 3143.73, 1923.53, 2351.69, 2966.39)))
CROWD = ((910.25, -0.045), (1510.79, 0.031), (3517.33, -0.012))
MODES = {"stop": (30, 1), "one": (LIMIT, 1), "four": (LIMIT, 4)}


def signal(t, offset, burst):
    weak = 0.06*tone(t, -offset, DRIFT)
    if burst:
        weak[:3*len(t)//8] = 0
        weak[5*len(t)//8:] = 0
        weak *= 2
    return weak


def inject(source, samples, case):
    """One change at a time. Pairs share the same sub-quantisation amplitude draws."""
    if case not in CASES:
        raise ValueError(case)
    t = np.arange(N) / source.rate
    x = samples.copy()
    if case in ("steady", "pair", "burst"):
        x += 0.25*tone(t, -source.rate/8)
    if case in ("crowd", "crowd_target"):
        for hz, drift in CROWD:
            x += 0.16*tone(t, -hz, drift)
    if case in TARGETS:
        x += signal(t, OFFSETS[source.key], case == "burst")
    return source.encode(x)


def run(output, key):
    source = Recording.load(key)
    samples = source.restore(5100 + list(HASHES).index(key))
    for case in CASES:
        data = inject(source, samples, case)
        for mode, (cap, peaks) in MODES.items():
            # Only the positive two-tone case needs a separate early-stop cost.
            if mode == "stop" and case != "pair":
                continue
            execute(output/key/case/mode, source.unit(data, cap, peaks))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--sources", nargs="+", choices=list(HASHES), default=list(HASHES))
    args = parser.parse_args()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(lambda key: run(args.output, key), args.sources))
