"""F69. One foreground can leave its own track or share the band with a second."""

from pathlib import Path
from typing import NamedTuple

import numpy as np

from experiments.background_audit import SOURCES
from experiments.drift_search import FFT, N, SAMPLE_RATE, signs, time_axis, tone
from experiments.fg_trials import sources
from experiments.older_inputs import KEYS as TW, streams
from experiments.transfer_inputs import Case, WIDTH, main

ROOT = Path("out/switch")
KEYS = (*SOURCES, *TW)
ARMS = ("steady", "gap", "jump", "hops", "slope", "parallel", "cross")
TARGETS = (("none", 0), ("full", 16), ("burst", 2), ("burst", 4))
SECONDS = FFT/SAMPLE_RATE


class Placement(NamedTuple):
    key: str
    j: int
    frequency: float
    rate: float
    centre: float  # segments since the first sample
    side: int
    separation: int
    relative: float
    phases: tuple

    @property
    def time(self):
        return (self.centre-8)*SECONDS

    @property
    def target(self):
        # Translate the specified separation at emission to the search reference epoch.
        return self.frequency-self.side*self.separation-self.relative*self.time/WIDTH

    @property
    def second(self):
        return self.frequency-self.side*.08*self.time/WIDTH


def draw(key, j):
    rng = np.random.default_rng([260690, KEYS.index(key), j])
    return Placement(key, j, rng.uniform(8000, 24000), rng.uniform(-.06, .06),
                     rng.integers(8, 57)/4, 1-2*(j % 2), (8, 16)[j//2 % 2],
                     float(rng.choice([-.035, .035])), tuple(rng.uniform(0, 2*np.pi, 3)))


def trials(p):
    for arm in ARMS:
        for target, span in TARGETS:
            yield Case(p.key, p.j, 16, arm, target, span, p.target, p.rate+p.relative, p.rate, p.side)


def placements():
    for key in KEYS:
        for j in range(8 if key in TW else 4):
            yield draw(key, j)


def expected():
    return [c for p in placements() for c in trials(p)]


def cycles(u, arm):
    """Integrated unit-height frequency excursion over four FFT durations."""
    x = np.clip(u+2, 0., 4.)
    if arm == "jump":
        return x
    if arm == "hops":
        return np.minimum(x, 4-x)
    if arm == "slope":
        return np.where(x <= 2, x*x/4, 2-(4-x)**2/4)
    raise ValueError(arm)


def envelope(u, span):
    return ((u >= -span/2) & (u < span/2))*np.sqrt(16/span)


def foreground(p, arm, t, u, bright):
    if arm == "steady":
        return bright
    if arm == "gap":
        return bright*((u < -2) | (u >= 2))*np.sqrt(16/12)
    if arm in ("jump", "hops", "slope"):
        return bright*np.exp(2j*np.pi*16*p.side*cycles(u, arm))
    if arm == "parallel":
        frequency, rate = p.frequency+12*p.side, p.rate
    elif arm == "cross":
        frequency, rate = p.second, p.rate+p.side*.08
    else:
        raise ValueError(arm)
    return bright+tone(t, frequency*WIDTH, rate)*np.exp(1j*p.phases[1])*np.sqrt(512/N)


def fixtures():
    records = {s.key: s for s in sources()+streams()}
    t = time_axis(N, SAMPLE_RATE)
    for p in placements():
        x = records[p.key].restore(69000+KEYS.index(p.key)*8+p.j)/np.sqrt(2)
        u = np.arange(N)/FFT-p.centre
        bright = tone(t, p.frequency*WIDTH, p.rate)*np.exp(1j*p.phases[0])*np.sqrt(2048/N)
        weak = tone(t, p.target*WIDTH, p.rate+p.relative)*np.exp(1j*p.phases[2])*np.sqrt(128/N)
        signals = {16: weak, 2: weak*envelope(u, 2), 4: weak*envelope(u, 4)}
        for c in trials(p):
            if not c.span:
                base = x+foreground(p, c.neighbour, t, u, bright)
                yield c, signs(base)
            else:
                yield c, signs(base+signals[c.span])


if __name__ == "__main__":
    main(ROOT, expected, builder=fixtures)
