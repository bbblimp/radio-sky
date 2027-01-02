"""F66. Sweep parallel spacing on F58 evaluation backgrounds outside F62."""

from pathlib import Path

import numpy as np

from experiments.background_audit import SOURCES
from experiments.drift_search import N, SAMPLE_RATE, signs, time_axis, tone
from experiments.fg_trials import sources
from experiments.nearby_inputs import PEAKS
from experiments.transfer_inputs import Case, HALF, WIDTH, main, window

ROOT = Path("out/spacing")
KEYS = tuple(k for k in SOURCES if k not in PEAKS)
DISTANCES = (3, 5, 6, 8, 12, 13, 16)


def draw(i, j):
    rng = np.random.default_rng([260660, i, j])
    return rng.uniform(8000, 24000), rng.uniform(-.16, .16), *rng.uniform(0, 2*np.pi, 2)


def cases(i, key, j):
    f, rate, _, _ = draw(i, j)
    sign = 1-2*(j % 2)
    for arm in ("steady", "gap"):
        yield Case(key, -1-j, 16, arm, "none", 0, f, None, rate, sign)
        for k, distance in enumerate(DISTANCES):
            place = j*len(DISTANCES)+k
            for target, length in (("full", 16), ("centre", 2)):
                yield Case(key, place, 16, arm, target, length, f+sign*distance, rate, rate, sign)


def expected():
    return [c for i, key in enumerate(KEYS) for j in range(8) for c in cases(i, key, j)]


def fixtures():
    t = time_axis(N, SAMPLE_RATE)
    gate = window(t/HALF, "centre", 2)
    gap = (window(t/HALF, "centre", 4) == 0)*np.sqrt(16/12)
    recorded = {s.key: s for s in sources()}
    shifts = {d: np.exp(2j*np.pi*t*WIDTH*d) for d in DISTANCES}
    for i, key in enumerate(KEYS):
        for j in range(8):
            f, rate, a, b = draw(i, j)
            x = recorded[key].restore(66000+8*i+j)/np.sqrt(2)
            common = tone(t, f*WIDTH, rate)*np.sqrt(128/N)
            bright, weak = 4*np.exp(1j*a)*common, np.exp(1j*b)*common
            for c in cases(i, key, j):
                if not c.span:
                    base = x+bright*(gap if c.neighbour == "gap" else 1)
                    yield c, signs(base)
                else:
                    if c.span == 16:
                        offset = shifts[DISTANCES[c.placement % len(DISTANCES)]]
                        signal = weak*(offset if c.direction == 1 else offset.conj())
                    yield c, signs(base+(signal if c.span == 16 else signal*gate))


if __name__ == "__main__":
    main(ROOT, expected, builder=fixtures)
