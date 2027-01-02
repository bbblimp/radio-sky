"""F50. New backgrounds, fixed neighbour gaps and variable burst durations."""

import argparse
import csv
from pathlib import Path
from typing import NamedTuple

import numpy as np

from experiments.drift_search import N, SAMPLE_RATE, signs, time_axis, tone
from experiments.interruption_inputs import GAPS, HALF, SHAPES, WIDTH, modulation, placement
from experiments.neighbours import threshold
from experiments.older_inputs import KEYS, streams

ROOT = Path("out/transfer")
RATIOS = (4, 16, 64)
SPANS = (2, 4, 8)
PLACEMENTS = 8


class Case(NamedTuple):
    source: str
    placement: int
    ratio: int
    neighbour: str
    target: str
    span: int
    centre: float | None
    rate: float | None
    bright_rate: float | None
    direction: int | None


def window(u, gate, span):
    if gate not in GAPS or span not in SPANS:
        raise ValueError("Unknown burst")
    first = -1 if gate == "start" else -span/16
    return ((u >= first) & (u < first+span/8))*np.sqrt(16/span)


def labels(key, j):
    f, strong, weak, a, b, direction = placement(np.random.default_rng([260500, int(key[2:]), j]))
    def case(ratio, shape, target, span):
        return Case(key, j, ratio, shape, target, span, f, weak, strong, direction)
    for ratio in (0, *RATIOS):
        for shape in SHAPES if ratio else ("none",):
            if ratio:
                yield case(ratio, shape, "none", 0), a, b
            yield case(ratio, shape, "full", 16), a, b
            for gate in GAPS if not ratio else (shape,) if shape in GAPS else ():
                for span in SPANS:
                    yield case(ratio, shape, gate, span), a, b


def cases(key):
    yield Case(key, -1, 0, "none", "none", 0, None, None, None, None), None, None
    for j in range(PLACEMENTS):
        yield from labels(key, j)


def fixtures(recordings=streams, schedule=cases, seed=50001):
    t = time_axis(N, SAMPLE_RATE)
    shapes = {s: modulation(t/HALF, s) for s in SHAPES}
    gates = {(g, n): window(t/HALF, g, n) for g in GAPS for n in SPANS}
    for i, src in enumerate(recordings()):
        x = src.restore(seed+i)/np.sqrt(2)
        current = None
        for c, a, b in schedule(src.key):
            if c.placement < 0:
                yield c, signs(x)
                continue
            if current != c.placement:
                current = c.placement
                bright = tone(t, c.centre*WIDTH, c.bright_rate)*np.exp(1j*a)*np.sqrt(128/N)
                weak = tone(t, c.centre*WIDTH, c.rate)*np.exp(1j*b)*np.sqrt(128/N)
                base = x
            if c.target == "none":
                path = shapes[c.neighbour]
                base = x + np.sqrt(c.ratio)*bright*(path if c.direction == 1 else path.conj())
                yield c, signs(base)
            else:
                yield c, signs(base+weak*gates.get((c.target, c.span), 1.))


def prepare(verify, root=ROOT, builder=fixtures, **options):
    root.mkdir(parents=True, exist_ok=True)
    with (root/"inputs.bin").open("rb" if verify else "wb") as f:
        for case, samples in builder(**options):
            data = np.packbits(samples > 0, bitorder="little").tobytes()
            if verify:
                if f.read(N//4) != data:
                    raise ValueError(f"Stale signs for {case}")
            else:
                f.write(data)
            yield case
        if verify and f.read(1):
            raise ValueError("Trailing signs")


def expected():
    return [c for key in KEYS for c, _, _ in cases(key)]


def main(root=ROOT, expected_cases=expected, **options):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    verify = parser.parse_args().verify
    trials = list(prepare(verify, root, **options))
    if trials != expected_cases():
        raise ValueError("Unexpected fixture sequence")
    if not verify:
        with (root/"inputs.csv").open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(Case._fields)
            writer.writerows(trials)
        (root/"settings.txt").write_text(f"{len(trials)} {threshold()}\n")
    print(len(trials), "verified" if verify else "written")


if __name__ == "__main__":
    main()
