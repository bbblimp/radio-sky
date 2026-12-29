"""F43–45. Phase-continuous neighbours with gaps, fading and changing drift."""

import argparse
import csv
from pathlib import Path
from typing import NamedTuple

import numpy as np

from experiments.drift_search import N, PG, Recording, SAMPLE_RATE, signs, time_axis, tone
from experiments.fg_trials import KEYS, sources
from experiments.neighbours import threshold
from experiments.track_inputs import HALF, WIDTH, placement

ROOT = Path("out/interruptions")
REACH = Path("out/reach")
GAPS = ("centre", "start")
SHAPES = ("straight", "curve", *GAPS, "fade", "corner", "ripple")


class Trial(NamedTuple):
    source: str
    split: str
    placement: int
    neighbour: str
    target: str
    centre: float | None
    rate: float | None
    bright_rate: float | None
    direction: int | None


def burst(u, name):
    if name == "centre":
        return (u >= -.25) & (u < .25)
    if name == "start":
        return u < -.5
    raise ValueError(name)


def modulation(u, name):
    """Integral of the extra frequency in cycles, plus a unit-RMS envelope."""
    amplitude = np.ones_like(u)
    if name in GAPS:
        amplitude[burst(u, name)] = 0
    elif name == "fade":
        amplitude = .1+.9*u**2
    if name in (*GAPS, "curve", "fade"):
        phase = 4*u**3
    elif name == "straight":
        phase = np.zeros_like(u)
    elif name == "corner":
        phase = 10*u*abs(u)
    elif name == "ripple":
        phase = 8*(1-np.cos(2*np.pi*u))/(2*np.pi)
    else:
        raise ValueError(name)
    return np.exp(2j*np.pi*WIDTH*HALF*phase)*amplitude/np.sqrt(np.mean(amplitude**2))


def inputs(reach=False):
    streams = sources()
    train = {s.key for s in sorted(streams, key=lambda s: s.jd)[:5]}
    if reach:
        streams = [s for s in streams if s.key in train]+[Recording.load(k) for k in PG]
    seed, restore = (260470, 47000) if reach else (260430, 43000)
    t = time_axis(N, SAMPLE_RATE)
    u = t/HALF
    shapes = {name: modulation(u, name) for name in SHAPES}
    gates = {g: 2.*burst(u, g) for g in GAPS}
    for s in streams:
        i = (KEYS+PG).index(s.key)
        if s.rate != SAMPLE_RATE:
            raise ValueError("Unexpected sampling rate")
        split = "train" if s.key in train else "test"
        x = s.restore(restore+i)/np.sqrt(2)
        yield Trial(s.key, split, -1, "none", "none", None, None, None, None), signs(x)
        for j in range(16 if s.key in PG else 8):
            f, strong, weak, a, b, direction = placement(np.random.default_rng([seed, i, j]))
            def case(neighbour, target):
                return Trial(s.key, split, j, neighbour, target, f, weak, strong, direction)
            y = tone(t, f*WIDTH, strong)*np.exp(1j*a)*np.sqrt(2048/N)
            z = tone(t, f*WIDTH, weak)*np.exp(1j*b)*np.sqrt(128/N)
            targets = {"full": z, **{g: z*gate for g, gate in gates.items()}}
            for target, signal in targets.items():
                yield case("none", target), signs(x+signal)
            for name, path in shapes.items():
                base = x+y*(path if direction == 1 else path.conj())
                yield case(name, "none"), signs(base)
                for target, signal in targets.items():
                    if target == "full" or name in GAPS:
                        yield case(name, target), signs(base+signal)


def prepare(root=ROOT, verify=False):
    root.mkdir(parents=True, exist_ok=True)
    with (root/"inputs.bin").open("rb" if verify else "wb") as f:
        for trial, samples in inputs(root == REACH):
            data = np.packbits(samples > 0, bitorder="little").tobytes()
            if verify:
                if f.read(N//4) != data:
                    raise ValueError(f"Stale input {trial}")
            else:
                f.write(data)
            yield trial
        if verify and f.read(1):
            raise ValueError("Extra inputs")


def directory():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reach", action="store_true", help="Separate PG evaluation for F47")
    return REACH if parser.parse_args().reach else ROOT


if __name__ == "__main__":
    root = directory()
    trials = list(prepare(root))
    with (root/"inputs.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(Trial._fields)
        out.writerows(trials)
    (root/"settings.txt").write_text(f"{len(trials)} {threshold()}\n")
