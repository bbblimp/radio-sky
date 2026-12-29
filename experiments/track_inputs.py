"""F37, F38 and F41. Pairs and target-free controls for the second drift search."""

import argparse
import csv
from dataclasses import astuple, dataclass
from itertools import chain
from pathlib import Path

import numpy as np

from experiments.drift_search import FFT, N, PG, Recording, SAMPLE_RATE, signs, time_axis, tone
from experiments.fg_trials import KEYS, sources
from experiments.neighbours import fixtures, threshold

ROOT = Path("out/tracks")
CURVES = Path("out/curves")
FIT = Path("out/fit")
CASES = ("cross0", "cross8", "cross32", "gap80", "parallel8")
STRESS = ("cross8", "parallel8")
ENERGIES = (256, 1024, 4096)
BENDS = (0, 1, 4, 16)
PLACEMENTS = 8
WIDTH = SAMPLE_RATE/FFT
HALF = N/(2*SAMPLE_RATE)


@dataclass(frozen=True)
class Trial:
    source: str
    placement: int
    energy: int
    case: str
    bright_bin: float | None = None
    bright_rate: float | None = None
    weak_bin: float | None = None
    weak_rate: float | None = None
    bend: int = 0

    def crossing(self):
        if self.weak_bin is None or not self.energy or self.bend:
            return ""
        speed = abs(self.weak_rate-self.bright_rate)
        return int(speed > 0 and abs(self.weak_bin-self.bright_bin)*WIDTH <= HALF*speed)


def placement(rng):
    centre = rng.uniform(8000, 24000)
    common = rng.uniform(-.04, .04)
    half = rng.uniform(.16, .24)*rng.choice([-1, 1])/2
    a, b = rng.uniform(0, 2*np.pi, 2)
    return centre, common+half, common-half, a, b, rng.choice([-1, 1])


def fresh(source, t):
    i = KEYS.index(source.key)
    x = source.restore(37000+i)/np.sqrt(2)
    yield Trial(source.key, -1, 0, "original"), signs(x)
    for j in range(PLACEMENTS):
        centre, strong, weak, a, b, direction = placement(np.random.default_rng([260370, i, j]))
        primary = tone(t, centre*WIDTH, strong)*np.exp(1j*a)/np.sqrt(N)
        targets = {}
        for case, gap in zip(CASES, (0, 8, 32, 80, 8)):
            f = centre+direction*gap
            rate = strong if case == "parallel8" else weak
            signal = tone(t, f*WIDTH, rate)*np.exp(1j*b)*np.sqrt(128/N)
            targets[case] = (f, rate, signal)
            yield Trial(source.key, j, 0, case, None, None, f, rate), signs(x+signal)
        for energy in ENERGIES:
            base = x+primary*np.sqrt(energy)
            yield Trial(source.key, j, energy, "bright", centre, strong), signs(base)
            for case in CASES if energy == 256 else STRESS:
                f, rate, signal = targets[case]
                yield Trial(source.key, j, energy, case, centre, strong, f, rate), signs(base+signal)


def inputs():
    for key, case, j, packed, centre, rate in fixtures():
        if case == "bright":
            bright = centre, rate
            trial = Trial(key, j, 256, "replay-bright", *bright)
        else:
            trial = Trial(key, j, 256, "replay-"+case, *bright, centre, rate)
        yield trial, packed
    t = time_axis(N, SAMPLE_RATE)
    for s in sources():
        yield from fresh(s, t)


def curvature(t, bend):
    """Unit phasor with instantaneous offset bend * WIDTH * (t/HALF)**2."""
    return np.exp(2j*np.pi*bend*WIDTH*t**3/(3*HALF**2))


def curved_inputs(fresh_fg=False):
    t = time_axis(N, SAMPLE_RATE)
    phases = {b: curvature(t, b) for b in BENDS}
    if fresh_fg:
        streams, seed, repeats, energies = sources(), 42, 4, (1024, 4096)
    else:
        streams, seed, repeats, energies = map(Recording.load, PG), 41, 16, (4096,)
    for i, source in enumerate(streams):
        key = source.key
        if source.rate != SAMPLE_RATE:
            raise ValueError("Unexpected sample rate")
        x = source.restore(seed*1000+i)/np.sqrt(2)
        yield Trial(key, -1, 0, "original"), signs(x)
        for j in range(repeats):
            rng = np.random.default_rng([260000+seed*10, i, j])
            centre, strong, weak, a, b, direction = placement(rng)
            sign = int(rng.choice([-1, 1]))
            primary = tone(t, centre*WIDTH, strong)*np.exp(1j*a)
            targets = {}
            for case, gap in (("cross0", 0), ("cross8", 8)):
                f = centre+direction*gap
                z = tone(t, f*WIDTH, weak)*np.exp(1j*b)*np.sqrt(128/N)
                targets[case] = (f, z)
                yield Trial(key, j, 0, case, None, None, f, weak), signs(x+z)
            for d, phasor in phases.items():
                if fresh_fg and d == 1:
                    continue
                for energy in energies:
                    base = x+primary*np.sqrt(energy/N)*(phasor if sign > 0 else phasor.conj())
                    yield Trial(key, j, energy, "bright", centre, strong, bend=d*sign), signs(base)
                    for case, (f, z) in targets.items():
                        yield Trial(key, j, energy, case, centre, strong, f, weak, d*sign), signs(base+z)


def prepare(root=ROOT, verify=False):
    """Store two bits per sample. Regenerate from pinned observations before scoring."""
    root.mkdir(parents=True, exist_ok=True)
    items = {ROOT: inputs(), CURVES: curved_inputs(),
             FIT: chain(curved_inputs(), curved_inputs(fresh_fg=True))}[root]
    with (root/"inputs.bin").open("rb" if verify else "wb") as f:
        for trial, packed in items:
            data = np.packbits(packed > 0, bitorder="little").tobytes()
            if len(data) != N//4:
                raise ValueError("Bad workunit length")
            if verify:
                if f.read(len(data)) != data:
                    raise ValueError(f"Stale fixture {trial}")
            else:
                f.write(data)
            yield trial
        if verify and f.read(1):
            raise ValueError("Extra inputs")


def directory():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--curves", action="store_const", const=CURVES, dest="root", help="PG curvature challenge")
    group.add_argument("--fit", action="store_const", const=FIT, dest="root", help="Quadratic mask comparison")
    return parser.parse_args().root or ROOT


if __name__ == "__main__":
    root = directory()
    trials = list(prepare(root))
    (root/"settings.txt").write_text(f"{len(trials)} {threshold()}\n")
    with (root/"inputs.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(Trial.__annotations__)
        out.writerows(map(astuple, trials))
