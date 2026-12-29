"""Paired equal-energy single-carrier, FM and three-carrier searches."""

import csv
import sys

import numpy as np

N = 256
TIME = np.arange(N)/N
ENERGY = 16
PHASES = np.arange(4) * np.pi/2
GAPS = (13, 19)
CASES = ("tone", "fm", "triple", "common", "offgrid", "mismatch")
METHODS = ("fft", "expanded")
SEED = 160153


def modulator(rate, phase):
    return np.exp(2j * np.sin(2*np.pi*rate*TIME + np.asarray(phase)[..., None]))


def waveform(case, centres, phases):
    """Component phases use columns 0,1,2 and the common FM phase uses 3."""
    if case not in CASES:
        raise ValueError(case)
    frequency = centres + (0.4 if case == "offgrid" else 0)
    carrier = np.exp(2j*np.pi*frequency[:, None]*TIME)
    signal = np.exp(1j*phases[:, 1:2])
    if case not in ("tone", "fm"):
        spacing = 16 if case == "mismatch" else 13
        side = np.exp(2j*np.pi*spacing*TIME)
        signal = (signal + np.exp(1j*phases[:, 0:1])*side.conj()
                  + np.exp(1j*phases[:, 2:3])*side)/np.sqrt(3)
    if case not in ("tone", "triple"):
        signal = signal * modulator(3.5 if case == "mismatch" else 3, phases[:, 3])
    return np.sqrt(ENERGY/N) * carrier * signal


def triple_score(power, gap):
    """Negative log survival of three independent unit exponential powers."""
    total = power[:, :-2*gap] + power[:, gap:-gap] + power[:, 2*gap:]
    return total - np.log1p(total + 0.5*total**2)


def search(samples):
    """Return the winning score and centre for both methods. No truth input."""
    if samples.ndim != 2 or samples.shape[1] != N:
        raise ValueError("Expected rows of 256 complex samples")
    trials = np.arange(len(samples))
    best = np.full(len(samples), -np.inf)
    winner = np.zeros(len(samples), dtype=int)
    for phase in (None, *PHASES):
        x = samples if phase is None else samples*modulator(3, phase).conj()
        power = abs(np.fft.fft(x, axis=1))**2/N
        for gap in (0, *GAPS):
            score = triple_score(power, gap) if gap else power
            peak = score.argmax(axis=1)
            value = score[trials, peak]
            if phase is None and gap == 0:
                baseline = value, peak
            improve = value > best
            best[improve] = value[improve]
            winner[improve] = peak[improve]+gap
    return np.column_stack((baseline[0], best)), np.column_stack((baseline[1], winner))


def simulate(seed, count, cases):
    rng = np.random.default_rng(seed)
    values = {case: [] for case in cases}
    for start in range(0, count, 256):
        n = min(count-start, 256)
        noise = (rng.standard_normal((n, N)) + 1j*rng.standard_normal((n, N)))/np.sqrt(2)
        centres = rng.integers(80, 176, size=n)
        phases = rng.uniform(0, 2*np.pi, (n, 4))
        for case in cases:
            x = noise if case == "noise" else noise + waveform(case, centres, phases)
            scores, found = search(x)
            # With the off-grid shift of 0.4 bin the same integer is still nearest.
            values[case].append((scores, found == centres[:, None]))
    return {case: tuple(np.vstack(a) for a in zip(*parts)) for case, parts in values.items()}


def experiment(train=50000, check=30000, trials=20000):
    calibration, null, test = np.random.SeedSequence(SEED).spawn(3)
    training, _ = simulate(calibration, train, ["noise"])["noise"]
    thresholds = np.quantile(training, 0.99, axis=0)
    evaluation = simulate(null, check, ["noise"])
    evaluation.update(simulate(test, trials, CASES))
    for case, (scores, correct) in evaluation.items():
        alarm = scores > thresholds
        centre = alarm & correct
        for i, method in enumerate(METHODS):
            counts = []
            for outcome in (alarm, centre):
                base, other = outcome[:, 0], outcome[:, i]
                counts.extend((other.sum(), (other & ~base).sum(), (base & ~other).sum()))
            if case == "noise":
                counts[3:] = [""]*3
            yield (case, method, len(scores), round(thresholds[i], 6), *counts)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("case", "method", "trials", "threshold", "alarms", "gained_alarms",
                     "lost_alarms", "centres", "gained_centres", "lost_centres"))
    writer.writerows(experiment())
