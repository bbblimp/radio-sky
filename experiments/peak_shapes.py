"""F61. Direct complex sums at previously selected peaks, including noise winners."""

import argparse

import numpy as np

from experiments.background_audit import SOURCES
from experiments.drift_search import FFT, N, SAMPLE_RATE, time_axis
from experiments.fg_trials import sources
from experiments.inject import unpack
from experiments.nearby_inputs import PEAKS
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, ROOT, check, emit, peak, read

SEGMENTS = N//FFT
HEADER = ("source", "rate", "bin", "gpu", "direct", "max_share", "coherent", "offset",
          *(f"segment{i}" for i in range(SEGMENTS)))
SUMMARY = ("source", "rate", "bin", "baseband_hz", "gpu", "direct", "noise_n", "as_strong",
           "shape_n", "max_share", "as_concentrated", "coherent", "as_coherent", "offset")


def shape(z):
    power = abs(z)**2
    trial = np.arange(-8, 9)/SEGMENTS
    phases = np.exp(-2j*np.pi*trial[:, None]*np.arange(SEGMENTS))
    coherence = abs((phases*z).sum(axis=1))**2/(SEGMENTS*power.sum())
    i = coherence.argmax()
    return power.sum(), power.max()/power.sum(), coherence[i], trial[i], *power


def measure(key, x, t, rate, index, score, cross_check=False):
    corrected = (x*np.exp(-1j*np.pi*rate*t*t)).reshape(SEGMENTS, FFT)
    kernel = np.exp(-2j*np.pi*index*np.arange(FFT)/FFT)
    z = (corrected*kernel).sum(axis=1)/np.sqrt(FFT)
    if cross_check:
        ref = np.fft.fft(corrected, axis=1)[:, index]/np.sqrt(FFT)
        np.testing.assert_allclose(z, ref, atol=1e-8, rtol=0)
    metrics = shape(z)
    if abs(score-metrics[0]) > .001:
        raise ValueError(f"Power mismatch {key} {score} {metrics[0]}")
    return key, rate, index, score, *(round(v, 9) for v in metrics)


def controls():
    rows = [r for r in read(RESULTS/"drift-noise.csv") if r["sample"] == "check"]
    if [int(r["id"]) for r in rows] != list(range(4096)):
        raise ValueError("Changed check sample")
    return {r["id"]: float(r["fine"]) for r in rows}


def measurements():
    t = time_axis(N, SAMPLE_RATE)
    original = {r["source"]: r for r in read(RESULTS/"mixture-scores.csv") if r["placement"] == "-1"}
    for src in sources():
        if src.key in SOURCES:
            r = original[src.key]
            yield measure(src.key, unpack(src.payload, N)/np.sqrt(2), t, float(r["primary_rate"]),
                          int(r["primary_bin"]), float(r["primary_score"]), True)
    rng = np.random.RandomState(260331)
    checks = controls()
    rows = [r for r in read(ROOT/"noise.csv") if r["method"] == "check"]
    if [r["id"] for r in rows] != list(checks):
        raise ValueError("Unexpected check winners")
    for r in rows:
        check(r)
        rate, index, score = peak(r, "fine")
        if score != checks[r["id"]]:
            raise ValueError("Different F33 winner")
        words = rng.randint(0, 2**32, N//16, dtype=np.uint32)
        if 46 <= score <= 52:
            bits = np.unpackbits(words.astype("<u4").view(np.uint8), bitorder="little")
            x = ((2.*bits[::2]-1)+1j*(2.*bits[1::2]-1))/np.sqrt(2)
            yield measure(r["id"], x, t, rate, index, score)


def study():
    table = read(RESULTS/"peak-shapes.csv")
    checks = controls()
    names = [k for k, s in checks.items() if 46 <= s <= 52]
    if [r["source"] for r in table] != [*SOURCES, *names]:
        raise ValueError("Invalid shape sample")
    for r in table:
        total = sum(float(r[f"segment{i}"]) for i in range(SEGMENTS))
        if not (abs(total-float(r["direct"])) < 1e-7 and abs(total-float(r["gpu"])) < .001 and
                0 < float(r["max_share"]) <= 1 and 0 <= float(r["coherent"]) <= 1):
            raise ValueError("Inconsistent shape")
        if r["source"] in checks and float(r["gpu"]) != checks[r["source"]]:
            raise ValueError("Wrong reference power")
        if r["source"] in PEAKS and not np.allclose(
                (int(r["bin"]), float(r["rate"])), PEAKS[r["source"]], atol=1e-12, rtol=0):
            raise ValueError("Wrong reference location")
    return table[:len(SOURCES)], table[len(SOURCES):], checks


def summary():
    records, sample, checks = study()
    for r in records:
        hz = ((int(r["bin"])+FFT//2) % FFT-FFT//2)*SAMPLE_RATE/FFT
        def count(key):
            return sum(float(s[key]) >= float(r[key]) for s in sample)
        yield (r["source"], r["rate"], r["bin"], hz, r["gpu"], r["direct"], len(checks),
               sum(s >= float(r["gpu"]) for s in checks.values()), len(sample),
               r["max_share"], count("max_share"), r["coherent"], count("coherent"), r["offset"])


def comparisons():
    records, sample, _ = study()
    cut = threshold()
    for name, rows in (("FG original", records), ("noise 46-52", sample)):
        def above(field):
            return {r["source"] for r in rows if float(r[field]) > cut}
        yield name+" GPU vs direct at winning coordinate", len(rows), above("gpu"), above("direct")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", action="store_true")
    if parser.parse_args().measure:
        emit(HEADER, measurements())
    else:
        emit(SUMMARY, summary())
