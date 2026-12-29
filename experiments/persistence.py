"""F23–F24. Search short groups without knowing the injected centre or model."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
import hashlib
from pathlib import Path

import numpy as np

from experiments.dual_search import PG, signs
from experiments.fg_trials import sources
from experiments.inject import N as SAMPLES, TEMPLATE, unpack, unarmour
from experiments.modulation import N, PHASES, modulator
from experiments.recordings import Recording

ROOT = Path("out/persistence")
LENGTH = 8
GROUPS = SAMPLES // (LENGTH*N)
CASES = ("tone", "fm", "common", "rate", "gap", "both", "random", "triangle", "burst")
BANKS = ("plain", "fixed", "wide")
RULES = ("peak", "adjacent", "sum")
METHODS = tuple(f"{b}_{r}" for b in BANKS for r in RULES)
RATES = (3, 2.5, 3.5, 4)
GAPS = tuple(range(11, 20))


def groups(data):
    """Reduce in time at each frequency BEFORE choosing the best frequency."""
    x = data.reshape(-1, LENGTH, N)
    return np.stack([x.max(axis=1), np.minimum(x[:, :-1], x[:, 1:]).max(axis=1),
                     x.sum(axis=1)], axis=1)


def models(samples):
    """Return scores at every bin. Maximise the sum before the monotone triplet transform."""
    narrow = np.zeros(samples.shape)
    triplets = np.zeros(samples.shape)
    original = None
    rotations = [(None, None)] + [(r, phase) for r in RATES for phase in PHASES]
    for rate, phase in rotations:
        x = samples if rate is None else samples * modulator(rate, phase).conj()
        p = abs(np.fft.fft(x, axis=1))**2 / N
        if rate is None:
            original = p
            single = p.copy()
        else:
            np.maximum(single, p, out=single)
        for gap in GAPS:
            total = p[:, :-2*gap] + p[:, gap:-gap] + p[:, 2*gap:]
            target = triplets[:, gap:-gap]
            np.maximum(target, total, out=target)
            if rate in (None, 3) and gap in (13, 19):
                target = narrow[:, gap:-gap]
                np.maximum(target, total, out=target)
        if rate == 3 and phase == PHASES[-1]:
            fixed_single = single.copy()

    def combine(peaks, sums):
        return np.maximum(peaks, sums - np.log1p(sums + .5*sums**2))
    fixed = combine(fixed_single, narrow)
    return original, fixed, combine(single, triplets)


def search(packed, shuffle=None):
    samples = (packed[..., 0] + 1j*packed[..., 1]).reshape(-1, N)/np.sqrt(2)
    scores = np.stack([np.concatenate(chunk) for chunk in zip(*(
        models(samples[i:i+256]) for i in range(0, len(samples), 256)))])
    def winners(data):
        merged = np.concatenate([groups(bank) for bank in data], axis=1)
        bins = merged.argmax(axis=-1)
        return np.take_along_axis(merged, bins[..., None], axis=-1)[..., 0], bins
    values = winners(scores)
    if shuffle is None:
        return values
    return values + winners(scores[:, shuffle])


def signal(case, centre, phase, rate, gap, burst, duration=1):
    t = np.arange(N*LENGTH)/N
    base = np.exp(2j*np.pi*centre[:, None]*t)
    if case not in ("tone", "fm"):
        side = np.exp(2j*np.pi*np.asarray(gap)[..., None]*t)
        base *= (np.exp(1j*phase[:, 0:1])*side.conj() + np.exp(1j*phase[:, 1:2])
                 + np.exp(1j*phase[:, 2:3])*side)
    else:
        base *= np.exp(1j*phase[:, 1:2])
    if case != "tone":
        wave = np.sin(2*np.pi*np.asarray(rate)[..., None]*t + phase[:, 3:4])
        if case == "triangle":
            wave = 2/np.pi*np.arcsin(wave)
        base *= np.exp(2j*wave)
    if case == "burst":
        start = burst[:, None]
        base *= (t >= start) & (t < start+duration)
    return base * np.sqrt(64 / (abs(base)**2).sum(axis=1, keepdims=True))


def restore(payload, seed):
    x = unpack(payload, SAMPLES).reshape(GROUPS, -1)
    rng = np.random.default_rng(seed)
    x.real *= abs(rng.standard_normal(x.shape))
    x.imag *= abs(rng.standard_normal(x.shape))
    return x/np.sqrt(2)


def inputs(payload, index):
    x = restore(payload, 23000+index)
    rng = np.random.default_rng([260230, index])
    centre = rng.integers(80, 176, GROUPS)
    phase = rng.uniform(0, 2*np.pi, (GROUPS, 4))
    rates = rng.uniform(2.4, 4.1, GROUPS)
    gaps = rng.uniform(10.5, 19.5, GROUPS)
    offset = rng.uniform(-.5, .5, GROUPS)
    burst = rng.integers(0, LENGTH, GROUPS)
    yield "original", signs(x), None
    for case in CASES:
        bins = centre + (offset if case == "random" else 0)
        rate = rates if case == "random" else (3.5 if case in ("rate", "both") else 3)
        gap = gaps if case == "random" else (16 if case in ("gap", "both", "triangle") else 13)
        yield case, signs(x + signal(case, bins, phase, rate, gap, burst)), bins


def recordings():
    with open("results/beam-history.csv") as f:
        expected = {r["stored_sha256"] for r in csv.DictReader(f) if r["stored_sha256"]}
    streams = [(s.key, s.payload) for s in sorted(sources(), key=lambda s: s.jd)]
    streams += [(key, Recording.load(key).payload) for key in PG]
    ref = TEMPLATE.read_bytes().split(b"<data length=")[1].split(b">", 1)[1].split(b"</data>")[0]
    streams.append(("reference", ref))
    for key, data in streams:
        expected.remove(hashlib.sha256(unarmour(data)[:SAMPLES//4].tobytes()).hexdigest())
    return streams


def run(job):
    index, (key, payload) = job
    for case, packed, truth in inputs(payload, index):
        path = ROOT/f"{key}-{case}.npz"
        if case == "original":
            perm = np.random.default_rng(24000+index).permutation(GROUPS*LENGTH)
            p, k, sp, sk = search(packed, perm)
            np.savez(path, scores=p, bins=k, shuffled=sp, shuffled_bins=sk)
            if index < 5:
                break
        else:
            p, k = search(packed)
            np.savez(path, scores=p, bins=k, truth=truth)
    return key


def cut(scores, budget):
    """Strict > cutoff retains at most the budget even under ties."""
    return np.sort(scores, axis=0)[-budget-1]


def calibrate(names, budget):
    values = []
    for key in names:
        with np.load(ROOT/f"{key}-original.npz") as ref:
            values.append(ref["scores"])
    scores = np.vstack(values)
    return np.r_[cut(scores, budget), cut(scores[:, [2, 8]], budget//2)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    ROOT.mkdir(exist_ok=True, parents=True)
    jobs = list(enumerate(recordings()))
    with ProcessPoolExecutor(max_workers=args.jobs) as pool:
        train = list(pool.map(run, jobs[:5]))
        np.savetxt(ROOT/"frozen.txt", calibrate(train, 40))
        print("Calibration complete", train, flush=True)
        for key in pool.map(run, jobs[5:]):
            print(key, flush=True)
