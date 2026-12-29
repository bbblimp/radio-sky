"""F51–52. Combine two visits without requiring common phase across visits."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.fg_modulation import quantise
from experiments.fg_trials import sources
from experiments.older_inputs import streams
from experiments.pulse_blocks import BLOCKS, GATES, LENGTH, ROTATIONS
from experiments.refinement_scores import emit

GRID = 4*LENGTH
METHODS = ("whole", "first", "louder", "joint", "wrong", "power", "mistimed")
CONTROLS = ("original", "pulse")
CASES = ("continuous", "aligned", "delayed", "once", "reset_on48", "reset_off48",
         "reset_on192", "reset_off192")
PHASE_CASES = CASES[:6]


def pulse_power(x, windows, grid):
    """Sum power across rotations via short, zero-padded linear autocorrelations."""
    longest = max(s.stop-s.start for s in windows)
    size = 1 << int(2*longest-1).bit_length()
    if grid < size:
        raise ValueError("Output grid too short")
    pulses = np.zeros((len(x), len(windows), size), dtype=complex)
    for i, s in enumerate(windows):
        pulses[:, i, :s.stop-s.start] = x[:, s]
    short = np.fft.fft(pulses, axis=2)
    lag = np.fft.ifft((abs(short)**2).sum(axis=1), axis=1)
    padded = np.zeros((len(x), grid), dtype=complex)
    padded[:, :longest] = lag[:, :longest]
    if longest > 1:
        padded[:, 1-longest:] = lag[:, 1-longest:]
    return np.fft.fft(padded, axis=1).real


def gates(length, rotations):
    phase = np.arange(length)*rotations/length*GATES
    edges = np.searchsorted(phase, np.arange(int(phase[-1])+2))
    for k in range(GATES):
        yield [slice(edges[i], edges[i+1]) for i in range(k, len(edges)-1, GATES)]


def spectra(x, rotations, grid=GRID):
    """Keep the best gate independently at each frequency for both statistics."""
    coherent = np.zeros((len(x), grid))
    power = np.zeros_like(coherent)
    for windows in gates(x.shape[1], rotations):
        mask = np.zeros(x.shape[1], dtype=bool)
        for s in windows:
            mask[s] = True
        count = mask.sum()
        score = abs(np.fft.fft(x*mask, n=grid, axis=1))**2/count
        np.maximum(coherent, score, out=coherent)
        np.maximum(power, pulse_power(x, windows, grid)/count, out=power)
    return coherent, power


def peak(score):
    index = np.argmax(score, axis=1)
    return score[np.arange(len(score)), index], index / 4


def search(x, y):
    whole = (abs(np.fft.fft(x, n=GRID, axis=1))**2 + abs(np.fft.fft(y, n=GRID, axis=1))**2)/LENGTH
    a, p = spectra(x, ROTATIONS)
    b, q = spectra(y, ROTATIONS)
    wrong1, mistimed1 = spectra(x, ROTATIONS+1)
    wrong2, mistimed2 = spectra(y, ROTATIONS+1)
    results = (whole, a, np.maximum(a, b), a+b, wrong1+wrong2, p+q, mistimed1+mistimed2)
    return np.column_stack([component for score in results for component in peak(score)])


def signals(x, truth, rng, second, rotations=ROTATIONS):
    size, length = x.shape
    t = np.arange(length)/length
    phase = rng.random((size, 1)) + t*rotations
    cycle = phase.astype(int)
    on = phase-cycle < 1/GATES
    off = (phase+.5) % 1 < 1/GATES
    field = (rng.standard_normal(x.shape)+1j*rng.standard_normal(x.shape))/np.sqrt(2)
    sky = x + 1.2*on*field
    yield "original", x
    yield "pulse", sky
    carrier = np.exp(2j*np.pi*(truth[:, None]*t+rng.random((size, 1))))
    shifts = rng.random((size, int(np.ceil(np.max(rotations)))+1))
    # The delayed window is wholly inside each rotation, away from the phase reset.
    reset = carrier*np.exp(2j*np.pi*shifts[np.arange(size)[:, None], cycle])

    def add(signal, mask, energy):
        return sky+signal*mask*np.sqrt(energy/mask.sum(axis=1, keepdims=True))

    yield "continuous", add(carrier, np.ones_like(on), 48)
    yield "aligned", add(carrier, on, 48)
    delayed = add(carrier, off, 48)
    yield "delayed", delayed
    yield "once", sky if second else delayed
    for energy in (48, 192):
        for name, mask in (("on", on), ("off", off)):
            yield f"reset_{name}{energy}", add(reset, mask, energy)


def pair_rows(task):
    number, pair, seed, cases, detector = task
    split = "train" if number < 3 else "test"
    truth = np.random.default_rng([260000+seed, number]).uniform(900, 3200, BLOCKS)
    def visit(j):
        x = pair[j].restore(100*seed + 2*number+j).reshape(BLOCKS, LENGTH)/np.sqrt(2)
        return signals(x, truth, np.random.default_rng([260001+seed, number, j]), bool(j))

    rows = []
    names = CONTROLS if split == "train" else CONTROLS + cases
    for expected, (a, left), (b, right) in zip(names, visit(0), visit(1)):
        if a != expected or a != b:
            raise ValueError("Changed case order")
        x, y = quantise(left), quantise(right)
        for i in range(0, BLOCKS, 8):
            scores = detector(x[i:i+8], y[i:i+8])
            for j, values in enumerate(scores, i):
                rows.append((split, pair[0].key, pair[1].key, j, a, truth[j],
                             *(round(v, 10) for v in values)))
    if len(rows) != len(names)*BLOCKS:
        raise ValueError("Missing cases")
    return rows


def run(jobs, seed=510, cases=CASES, detector=search):
    bank = sorted(sources(), key=lambda s: s.jd)[:6] + streams()
    if len(bank) != 12:
        raise ValueError("Missing recordings")
    tasks = [(i, bank[2*i:2*i+2], seed, cases, detector) for i in range(6)]
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        for group in pool.map(pair_rows, tasks):
            yield from group


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    emit(("split", "a", "b", "block", "case", "truth",
          *(name+"_"+k for name in METHODS for k in ("score", "bin"))), run(args.jobs))
