"""F62–63. Matched weak tracks around the two F60 maxima and translated copies."""

from itertools import product
from pathlib import Path

import numpy as np

from experiments.drift_search import N, SAMPLE_RATE, signs, time_axis, tone
from experiments.fg_trials import sources
from experiments.transfer_inputs import Case, HALF, WIDTH, main, window

ROOT = Path("out/nearby")
PEAKS = {"FG03853": (4988, .17375), "FG04221": (47451, -.12125)}
OFFSETS = (0, -.5, .5, -1, 1, -2, 2, -8, 8)
RATES = (0., -.02, .02)
PLACES = tuple(product(range(8), (0, 512), OFFSETS, RATES))


def cases(key):
    f, rate = PEAKS[key]
    for place, (draw, shift, delta, drift) in enumerate(PLACES):
        if not (shift or delta or drift):
            # Both controls are shared across offsets for this restoration.
            for arm in ("none", "far"):
                yield Case(key, -1-draw, 0 if arm == "none" else 16, arm,
                           "none", 0, None, None, None if arm == "none" else .06, None)
        for arm in ("none", "far", "parallel"):
            bright = {"none": None, "far": .06, "parallel": rate+drift}[arm]
            for name, span in (("none", 0), ("full", 16), ("centre", 2)):
                if not span and arm != "parallel":
                    continue
                yield Case(key, place, 0 if arm == "none" else 16, arm, name, span,
                           f+shift+delta, rate+drift, bright, None)


def expected():
    return [c for k in PEAKS for c in cases(k)]


def fixtures():
    t = time_axis(N, SAMPLE_RATE)
    gate = window(t/HALF, "centre", 2)
    recorded = {s.key: s for s in sources()}
    for i, (key, (f, _)) in enumerate(PEAKS.items()):
        current = None
        for c in cases(key):
            if c.placement < 0:
                if c.neighbour == "none":
                    draw = -1-c.placement
                    a, b = np.random.default_rng([260620, i, draw]).uniform(0, 2*np.pi, 2)
                    x = recorded[key].restore(62000+8*i+draw)/np.sqrt(2)
                    strong = np.exp(1j*a)*np.sqrt(16*128/N)
                    far = x+strong*tone(t, (f+1024)*WIDTH, .06)
                yield c, signs(x if c.neighbour == "none" else far)
                continue
            if current != c.placement:
                current = c.placement
                weak = tone(t, c.centre*WIDTH, c.rate)*np.exp(1j*b)*np.sqrt(128/N)
                parallel = x+strong*tone(t, (c.centre+8)*WIDTH, c.rate)
            base = {"none": x, "far": far, "parallel": parallel}[c.neighbour]
            if c.span:
                base = base+(weak if c.span == 16 else weak*gate)
            yield c, signs(base)


if __name__ == "__main__":
    main(ROOT, expected, builder=fixtures)
