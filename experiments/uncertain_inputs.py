"""New clock and motion injections with observation-level calibration splits."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import islice

import numpy as np

from experiments.uncertain_search import FIELDS, METHODS, search
from experiments.visit_search import (BLOCKS, LENGTH, ROTATIONS, emit, quantise, signals,
                                      sources, streams)

# Positive magnitudes in 1/32 cycles per block and 1/8 Fourier bins.
ERRORS = (0, 1, 3, 4, 8)
MOVING = (3, 17, 51)
CONTROL = {"original": (0, 0), **{f"pulse{k}": (k, 0) for k in ERRORS}}
INJECTED = {**{f"clock{k}": (k, 0) for k in ERRORS},
            **{f"move{k}": (0, k) for k in MOVING},
            "combined": (3, 17), "once": (0, 0), "reset": (0, 0)}
CONDITIONS = {**CONTROL, **INJECTED}
TRAIN = ("original", "pulse0")
DENSE = (*TRAIN, "clock0", "once", "reset")
HEADER = ("split", "left", "right", "case", "block", "truth", "cycles32", "shift8",
          *(m+"_"+k for m in METHODS for k in FIELDS))


def draws(pair):
    return np.random.default_rng([260550, pair]).uniform(900, 3200, BLOCKS)


def offsets(name):
    cycles, change = CONDITIONS[name]
    j = np.arange(BLOCKS)
    return cycles*(1-2*(j % 2)), change*(1-2*((j//2) % 2))


def injected(x, truth, pair, visit, name):
    error, shift = offsets(name)
    label = {"original": "original", "once": "once", "reset": "reset_off48"}.get(
        name, "pulse" if name in CONTROL else "delayed")
    rng = np.random.default_rng([260551, pair, visit])
    rate = ROTATIONS + error[:, None]/32
    for case, wave in signals(x, truth+visit*shift/8, rng, bool(visit), rotations=rate):
        if case == label:
            return quantise(wave)
    raise ValueError(label)


def rows(task):
    number, pair, section = task
    truth = draws(number)
    split = "train" if number < 3 else "test"
    x, y = [s.restore(55000+2*number+j).reshape(BLOCKS, LENGTH)/np.sqrt(2)
            for j, s in enumerate(pair)]
    output = []
    for name in section:
        cycles, change = offsets(name)
        a = injected(x, truth, number, 0, name)
        b = injected(y, truth, number, 1, name)
        for start in range(0, BLOCKS, 8):
            end = min(start+8, BLOCKS)
            result = search(a[start:end], b[start:end], name in DENSE)
            for i in range(start, end):
                values = []
                for m in METHODS:
                    if m not in result:
                        values.extend([""]*len(FIELDS))
                        continue
                    score, fa, fb, clock, gap = result[m][i-start]
                    values.extend((round(score, 10), round(fa, 10), "" if m == "first" else round(fb, 10),
                                   int(clock), round(gap, 10)))
                output.append((split, pair[0].key, pair[1].key, name, i, truth[i],
                               cycles[i], change[i], *values))
    return output


def run(jobs):
    bank = sorted(sources(), key=lambda s: s.jd)[:6] + streams()
    if len(bank) != 12:
        raise ValueError("Incomplete clock recordings")
    tasks = []
    for i in range(6):
        names = iter(TRAIN if i < 3 else CONDITIONS)
        while section := tuple(islice(names, 3)):
            tasks.append((i, bank[2*i:2*i+2], section))
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for group in pool.map(rows, tasks, chunksize=1):
            yield from group


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    emit(HEADER, run(parser.parse_args().jobs))
