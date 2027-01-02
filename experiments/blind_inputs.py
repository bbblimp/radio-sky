"""F74. PG transfer with fresh placements and unseen burst durations."""

from pathlib import Path

import numpy as np

from experiments.drift_search import FFT, N, PG, SAMPLE_RATE, Recording, signs, time_axis, tone
from experiments.switch_inputs import ARMS, Placement, WIDTH, envelope, foreground
from experiments.transfer_inputs import Case, main

ROOT = Path("out/blind")


def draw(key, j):
    rng = np.random.default_rng([260740, PG.index(key), j])
    return Placement(key, j, rng.uniform(8000, 24000), rng.uniform(-.06, .06),
                     rng.integers(8, 57)/4, 1-2*(j % 2), int(rng.integers(6, 19)),
                     rng.choice([-1, 1])*rng.uniform(.02, .065), tuple(rng.uniform(0, 2*np.pi, 3)))


def trials(p):
    for arm in ARMS:
        for span in (0, 1, 3):
            yield Case(p.key, p.j, 16, arm, "burst" if span else "none", span,
                       p.target, p.rate+p.relative, p.rate, p.side)


def expected():
    return [c for k in PG for j in range(8) for c in trials(draw(k, j))]


def fixtures():
    t = time_axis(N, SAMPLE_RATE)
    for i, key in enumerate(PG):
        src = Recording.load(key)
        for j in range(8):
            p = draw(key, j)
            x = src.restore(74000+8*i+j)/np.sqrt(2)
            u = np.arange(N)/FFT-p.centre
            bright = tone(t, p.frequency*WIDTH, p.rate)*np.exp(1j*p.phases[0])*np.sqrt(2048/N)
            weak = tone(t, p.target*WIDTH, p.rate+p.relative)*np.exp(1j*p.phases[2])*np.sqrt(128/N)
            for c in trials(p):
                if not c.span:
                    base = x+foreground(p, c.neighbour, t, u, bright)
                    yield c, signs(base)
                else:
                    yield c, signs(base+weak*envelope(u, c.span))


if __name__ == "__main__":
    main(ROOT, expected, builder=fixtures)
