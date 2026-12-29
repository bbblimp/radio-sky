"""New crowded workunit pairs for the F20 reporting test."""

from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from experiments.fg_trials import KEYS, PERIOD, PULSE_HZ, boundary, sources
from experiments.field_trials import CROWD
from experiments.inject import DRIFT, N, tone
from experiments.recordings import execute

OUTPUT = Path("out/overlap")


def placement(edge, index, seed):
    rng = np.random.default_rng(seed)
    neighbour = edge + rng.uniform(0, 10)
    return neighbour, rng.uniform(7.5, 12), (-1)**index, rng.uniform(.055, .075)


def design(key):
    index = KEYS.index(key)
    return placement(boundary(key), index, [260200, index])


def challenge(source):
    return inject(source, 20000+KEYS.index(source.key), design(source.key))


def inject(source, seed, target):
    x = source.restore(seed)
    t = np.arange(N)/source.rate
    neighbour, gap, side, amplitude = target
    for hz, drift in (CROWD[0], (neighbour, 0), CROWD[2]):
        x += .16*tone(t, -hz, drift)
    x += .30*tone(t, -PULSE_HZ)*((t/PERIOD) % 1 < .125)
    yield "absent", source.encode(x)
    x += amplitude*tone(t, -(neighbour+side*gap), side*DRIFT)
    yield "present", source.encode(x)


def generate(source):
    for case, data in challenge(source):
        execute(OUTPUT/source.key/case, source.unit(data, peaks=8))


if __name__ == "__main__":
    with ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(generate, sources()))
