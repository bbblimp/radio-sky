"""F46. A supplied pulse period, unknown phase, and fractional carrier bins on FG signs."""

import argparse
from typing import NamedTuple

import numpy as np

from experiments.drift_search import N, SAMPLE_RATE
from experiments.fg_modulation import quantise
from experiments.fg_trials import KEYS, sources
from experiments.pulse_clock import PERIOD
from experiments.refinement_scores import emit

LENGTH = 8192
BLOCKS = N//LENGTH
ROTATIONS = LENGTH/(SAMPLE_RATE*PERIOD)
METHODS = ("whole", "clock", "wrong", "combined")
CASES = ("original", "pulse", "continuous", "aligned", "opposite", "missing", "reset")
GATES = 8


class Peak(NamedTuple):
    score: np.ndarray
    index: np.ndarray


def best(x, samples, factor=1):
    power = abs(np.fft.fft(x, n=x.shape[1]*factor, axis=1))**2
    k = power.argmax(axis=1)
    return Peak(power[np.arange(len(x)), k]/samples, k/factor)


def choose(a, b):
    take = b.score > a.score
    return Peak(np.where(take, b.score, a.score), np.where(take, b.index, a.index))


def gated(x, rotations, factor=1):
    phase = (np.arange(x.shape[1])*rotations/x.shape[1] % 1 * GATES).astype(int)
    peak = None
    for k in range(GATES):
        mask = phase == k
        candidate = best(x*mask, mask.sum(), factor)
        peak = candidate if peak is None else choose(peak, candidate)
    return peak


def search(x, factor=1):
    whole = best(x, x.shape[1], factor)
    clock = gated(x, ROTATIONS, factor)
    wrong = gated(x, ROTATIONS+1, factor)
    combined = choose(whole, Peak(clock.score-np.log(GATES), clock.index))
    return dict(zip(METHODS, (whole, clock, wrong, combined)))


def signals(x, rng):
    """One random realisation per block, shared across all search methods."""
    size, length = x.shape
    time = np.arange(length)/length
    origin = rng.random((size, 1))
    truth = rng.uniform(900, 3200, size)
    phi = rng.uniform(0, 2*np.pi, (size, 1))
    phase = origin + time*ROTATIONS
    cycle = phase.astype(int)
    on = phase-cycle < 1/GATES
    off = ((phase+.5) % 1) < 1/GATES
    noise = (rng.standard_normal(x.shape)+1j*rng.standard_normal(x.shape))/np.sqrt(2)
    sky = x+1.2*on*noise
    yield "original", truth, x
    yield "pulse", truth, sky
    shape = (size, int(np.ceil(ROTATIONS))+1)
    active = rng.random(shape) < .5
    shifts = rng.uniform(0, 2*np.pi, shape)
    row = np.arange(size)[:, None]
    missing = on & active[row, cycle]
    # The first fully observed rotation always includes an on-pulse.
    missing |= (~missing.any(axis=1)[:, None]) & on & (cycle == 1)
    carrier = np.exp(1j*(2*np.pi*truth[:, None]*time+phi))
    for label, window in (("continuous", np.ones_like(on)), ("aligned", on), ("opposite", off),
                          ("missing", missing), ("reset", on)):
        z = carrier*window*np.sqrt(48/window.sum(axis=1, keepdims=True))
        if label == "reset":
            z *= np.exp(1j*shifts[row, cycle])
        yield label, truth, sky+z


def simulate(fine=False):
    streams = sources()
    train = {s.key for s in sorted(streams, key=lambda s: s.jd)[:5]}
    data = {}
    for s in streams:
        i = KEYS.index(s.key)
        x = s.restore((48000 if fine else 46000)+i).reshape(BLOCKS, LENGTH)/np.sqrt(2)
        split = "train" if s.key in train else "test"
        for label, truth, samples in signals(x, np.random.default_rng([260480 if fine else 260460, i])):
            samples = quantise(samples)
            peaks = search(samples)
            if fine:
                peaks.update({name+"4": p for name, p in search(samples, 4).items()})
            data[split, s.key, label] = (truth, peaks)
            if split == "train" and label == "pulse":
                break
    return data


def accepted(peak, truth, cut):
    return (peak.score > cut) & (abs(peak.index-truth) <= .5)


def harmonic(index, truth):
    diff = index-truth
    order = np.rint(diff/ROTATIONS)
    return (abs(order) >= 1) & (abs(order) <= 4) & (abs(diff-order*ROTATIONS) <= .5)


def summarize(data):
    methods = tuple(next(iter(data.values()))[1])
    for mode, calibration, budget in (("frozen", "train", 10), ("equal", "test", 20)):
        cuts = {}
        for m in methods:
            values = np.concatenate([peaks[m].score for (split, key, label), (_, peaks) in data.items()
                                     if split == calibration and label == "pulse"])
            if len(values) != budget*64:
                raise ValueError("Missing calibration blocks")
            cuts[m] = np.sort(values)[-budget-1]
        for (split, key, label), (truth, peaks) in data.items():
            if split == "train" and mode == "equal":
                continue
            control = data[split, key, "pulse"][1]
            absent = {m: accepted(control[m], truth, cuts[m]) for m in methods}
            hits = {m: accepted(peaks[m], truth, cuts[m]) & ~absent[m] for m in methods}
            for m, peak in peaks.items():
                alert = peak.score > cuts[m]
                metrics = [""]*(3+2*len(METHODS))
                if label not in ("original", "pulse"):
                    metrics = [hits[m].sum(), absent[m].sum(), (alert & harmonic(peak.index, truth)).sum()]
                    for ref in METHODS:
                        metrics.extend(((hits[m] & ~hits[ref]).sum(), (~hits[m] & hits[ref]).sum()))
                yield (split, key, label, mode, m, len(truth), round(cuts[m], 10), alert.sum(), *metrics)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fine", action="store_true", help="F48 fresh placements and quarter-bin trials")
    args = parser.parse_args()
    emit(("split", "source", "case", "mode", "method", "n", "cut", "alerts", "positive", "absent",
          "harmonic", *(x+"_"+m for m in METHODS for x in ("gain", "loss"))), summarize(simulate(args.fine)))
