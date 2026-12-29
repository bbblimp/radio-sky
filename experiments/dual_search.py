"""F19. Keep the ordinary FFT alert separate from the modulation candidate."""

import argparse
import csv
from pathlib import Path
from statistics import median
import sys
from time import perf_counter

import numpy as np

from experiments.fg_trials import sources
from experiments.inject import unpack, N as SAMPLES
from experiments.modulation import CASES, N, search, waveform
from experiments.recordings import HASHES, Recording

PG = tuple(k for k in HASHES if k.startswith("PG"))
CONDITIONS = ("original", *CASES)
POLICIES = ("plain", "preserve", "split")
ROOT = Path("out/dual")
BLOCKS = SAMPLES // N


def signs(x):
    return np.stack((x.real >= 0, x.imag >= 0), axis=-1).astype(np.int8)*2-1


def scores(packed):
    """The CPU and GPU paths take pairs of signed bytes as input."""
    if packed.shape[1:] != (N, 2):
        raise ValueError("Expected a pair of signs per complex sample")
    samples = (packed[:, :, 0]+1j*packed[:, :, 1])/np.sqrt(2)
    return search(samples)


def thresholds():
    null = []
    for source in sorted(sources(), key=lambda s: s.jd)[:5]:
        x = unpack(source.payload, SAMPLES).reshape(-1, N)
        null.append(scores(signs(x))[0])
    raw, expanded = np.vstack(null).T
    return np.array([np.quantile(raw, .99), np.quantile(raw, .991), np.quantile(expanded, .999)])


def decisions(power, cuts):
    """Flags for primary at 1%, primary at 0.9%, and secondary at 0.1%."""
    a, b, c = cuts
    return ((power[:, 0] > a).astype(np.uint8) + 2*(power[:, 0] > b).astype(np.uint8)
            + 4*(power[:, 1] > c).astype(np.uint8))


def selection(flags, centres, mode):
    keep = (flags & (2 if mode == "split" else 1)) != 0
    extra = ((flags & 4) != 0) & (mode != "plain")
    extra &= ~keep | (centres[:, 1] != centres[:, 0])
    return np.column_stack((keep, extra))


def evaluate(packed, cuts):
    power, centres = scores(packed)
    return power, centres, decisions(power, cuts)


def inputs(key):
    i = PG.index(key)
    source = Recording.load(key)
    x = source.restore(19000+i).reshape(-1, N)/np.sqrt(2)
    rng = np.random.default_rng([260191, i])
    truth = rng.integers(80, 176, size=len(x))
    phases = rng.uniform(0, 2*np.pi, (len(x), 4))
    yield "original", signs(x), None
    for case in CASES:
        y = x+waveform(case, truth, phases)
        yield case, signs(y), truth+(0.4 if case == "offgrid" else 0)


def correct(flags, centres, mode, truth):
    return (selection(flags, centres, mode) & (abs(centres-truth[:, None]) <= .5)).any(axis=1)


def measures(key, case, flags, centres, control, truth):
    for mode in POLICIES:
        selected = selection(flags, centres, mode)
        counts = [""]*7
        if truth is not None:
            hits = correct(flags, centres, mode, truth)
            plain = correct(flags, centres, "plain", truth)
            absent = correct(*control, mode, truth)
            plain_clean = plain & ~correct(*control, "plain", truth)
            clean = hits & ~absent
            counts = [hits.sum(), (hits & ~plain).sum(), (plain & ~hits).sum(),
                      absent.sum(), (absent & hits).sum(),
                      (clean & ~plain_clean).sum(), (plain_clean & ~clean).sum()]
        yield (key, case, mode, len(selected), selected.any(axis=1).sum(), selected.sum(), *counts)


def study(export=False):
    cuts = thresholds()
    if export:
        ROOT.mkdir(parents=True, exist_ok=True)
        np.savetxt(ROOT/"cuts.txt", cuts)
    cpu_times = []
    for key in PG:
        for case, packed, truth in inputs(key):
            if export:
                # Warm once, take three complete in-memory measurements.
                evaluate(packed, cuts)
                times = []
                for _ in range(3):
                    start = perf_counter()
                    power, centres, flags = evaluate(packed, cuts)
                    times.append(1000*(perf_counter()-start))
                prefix = ROOT/f"{key}-{case}"
                packed.tofile(prefix.with_suffix(".bin"))
                np.savez(prefix.with_suffix(".npz"), power=power, centres=centres, flags=flags)
                cpu_times.append([key, case, median(times)])
            else:
                power, centres, flags = evaluate(packed, cuts)
            if case == "original":
                control = flags, centres
            yield from measures(key, case, flags, centres, control, truth)
    if export:
        with (ROOT/"cpu.csv").open("w") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(["source", "case", "cpu_ms"])
            writer.writerows(cpu_times)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export", action="store_true", help="Prepare device fixtures under out/dual")
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "case", "policy", "blocks", "alarms", "candidates",
                     "centres", "gained", "lost", "absent", "both", "positive_gain", "positive_loss"))
    writer.writerows(study(parser.parse_args().export))
