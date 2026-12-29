"""Follow-up on the two Voyager channels with new amplitudes and target placements."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from pathlib import Path
import sys

import numpy as np

from experiments.field_trials import CROWD, signal
from experiments.field_scores import analyse, read
from experiments.inject import N, tone
from experiments.recordings import Recording, execute

BANDS = ("carrier", "data_channel")
POSITIONS = ("near", "middle", "high")


def design(key, position):
    """Separate receiver draws per placement, shared between target and control."""
    seed = 6200 + 3*BANDS.index(key) + POSITIONS.index(position)
    rng = np.random.default_rng([seed, 19])
    limits = {"near": (1529, 1556), "middle": (2050, 3000), "high": (3650, 4300)}
    return seed, rng.uniform(*limits[position]), rng.uniform(0.045, 0.075)


def trial(root, key, position, peaks):
    source = Recording.load(key)
    seed, offset, amplitude = design(key, position)
    x = source.restore(seed)
    t = np.arange(N) / source.rate
    folder = root/key/position
    target = (amplitude/0.06)*signal(t, offset, False)
    execute(folder/"target_only", source.unit(source.encode(x+target), peaks=peaks))
    for hz, drift in CROWD:
        x += 0.16*tone(t, -hz, drift)
    execute(folder/"control", source.unit(source.encode(x), peaks=peaks))
    x += target
    execute(folder/"target", source.unit(source.encode(x), peaks=peaks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--peaks", type=int, choices=[4, 8], default=4)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    pairs = [(k, p) for k in BANDS for p in POSITIONS]
    if args.output is None:
        args.output = Path("out/priority" if args.peaks == 4 else "out/priority8")
    if args.run:
        with ThreadPoolExecutor(max_workers=args.jobs) as pool:
            list(pool.map(lambda pair: trial(args.output, *pair, args.peaks), pairs))
    writer = None
    for key, position in pairs:
        seed, offset, amp = design(key, position)
        source = Recording.load(key)
        for case in ("control", "target", "target_only"):
            folder = args.output/key/position/case
            unit = (folder/"work_unit.sah").read_bytes()
            payload = unit.split(b"<data length=")[1].split(b">", 1)[1].split(b"</data>")[0]
            if unit != source.unit(payload, peaks=args.peaks):
                raise ValueError(f"Unexpected peak limit or input in {folder}")
            rows, costs = read(folder)
            data = dict(source=key, position=position, case=case, peaks=args.peaks, seed=seed,
                        offset_hz=round(offset, 5), amplitude=round(amp, 6),
                        **analyse(source, rows, False, offset), **costs)
            if not writer:
                writer = csv.DictWriter(sys.stdout, fieldnames=data.keys(), lineterminator="\n")
                writer.writeheader()
            writer.writerow(data)


if __name__ == "__main__":
    main()
