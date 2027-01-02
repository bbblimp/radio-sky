"""F68. Test fixed foreground masks on separate TW recordings and gap positions."""

from pathlib import Path

import numpy as np

from experiments.drift_search import N, SAMPLE_RATE, signs, time_axis, tone
from experiments.older_inputs import KEYS, streams
from experiments.transfer_inputs import Case, RATIOS, WIDTH, main

ROOT = Path("out/gap")
DISTANCES = (3, 8, 16)
ARMS = ("steady", "central", "early")


def draw(i, j):
    rng = np.random.default_rng([260680, i, j])
    return rng.uniform(8000, 24000), rng.uniform(-.16, .16), *rng.uniform(0, 2*np.pi, 2)


def cases(i, key, j):
    f, rate, _, _ = draw(i, j)
    sign = 1-2*(j % 2)
    for ratio in RATIOS:
        for arm in ARMS:
            yield Case(key, -1-j, ratio, arm, "none", 0, f, None, rate, sign)
            for k, distance in enumerate(DISTANCES):
                yield Case(key, j*len(DISTANCES)+k, ratio, arm, "burst", 2,
                           f+sign*distance, rate, rate, sign)


def expected():
    return [c for i, key in enumerate(KEYS) for j in range(8) for c in cases(i, key, j)]


def envelopes(arm, segment):
    centre = 3.5 if arm == "early" else 7.5
    distance = abs(segment-centre)
    mask = np.ones_like(distance) if arm == "steady" else (distance > 2)*np.sqrt(16/12)
    return mask, (distance < 1)*np.sqrt(16/2)


def fixtures():
    t = time_axis(N, SAMPLE_RATE)
    windows = {arm: envelopes(arm, np.arange(N)//(N//16)) for arm in ARMS}
    shifts = {d: np.exp(2j*np.pi*t*WIDTH*d) for d in DISTANCES}
    for i, src in enumerate(streams()):
        for j in range(8):
            f, rate, a, b = draw(i, j)
            x = src.restore(68000+8*i+j)/np.sqrt(2)
            common = tone(t, f*WIDTH, rate)*np.sqrt(128/N)
            bright, weak = np.exp(1j*a)*common, np.exp(1j*b)*common
            for c in cases(i, src.key, j):
                mask, gate = windows[c.neighbour]
                if not c.span:
                    base = x+bright*np.sqrt(c.ratio)*mask
                    yield c, signs(base)
                else:
                    offset = shifts[DISTANCES[c.placement % len(DISTANCES)]]
                    signal = weak*(offset if c.direction == 1 else offset.conj())
                    yield c, signs(base+signal*gate)


if __name__ == "__main__":
    main(ROOT, expected, builder=fixtures)
