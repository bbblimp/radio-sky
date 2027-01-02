"""F67. Measure where the segment mask went during the two-segment injections."""

import argparse

import numpy as np

from experiments.anchor import RESULTS, emit, load, read, sweep
from experiments.drift_search import FFT, N, SAMPLE_RATE, time_axis
from experiments.track_inputs import WIDTH

HEADER = ("id", "source", "arm", "distance", "segment", "power", "offset",
          "distance_from_target", "active8", "anchor8", "active12", "anchor12")


def trace():
    _, (before, after) = load("spacing")
    t = time_axis(N, SAMPLE_RATE)[7*FFT:9*FFT]
    with (sweep.ROOT/"inputs.bin").open("rb") as f:
        for i, (r, s) in enumerate(zip(before, after)):
            if r["target"] != "centre":
                continue
            f.seek((i*N+7*FFT)//4)
            raw = np.frombuffer(f.read(2*FFT//4), dtype=np.uint8)
            v = 2.*np.unpackbits(raw, bitorder="little")-1
            x = (v[::2]+1j*v[1::2])/np.sqrt(2)
            k, rate = int(r["primary_bin"]), float(r["primary_rate"])
            y = x*np.exp(-1j*np.pi*rate*t*t)
            delta = np.arange(-96, 97)
            spectrum = np.fft.fft(y.reshape(2, FFT), axis=1)
            window = abs(spectrum[:, (k+delta) % FFT])**2/FFT
            for j, power in enumerate(window):
                best = power.argmax()
                segment = j+7
                target = float(r["centre"])+(float(r["rate"])-rate)*(j-.5)*FFT/SAMPLE_RATE/WIDTH
                flags = [int(z[f"active{m}"]) >> segment & 1 for m in (8, 12) for z in (r, s)]
                if flags[::2] != [int(power[best] > m) for m in (8, 12)]:
                    raise ValueError("CPU and GPU segment masks disagree")
                yield (i, r["source"], r["neighbour"], sweep.DISTANCES[int(r["placement"]) % len(sweep.DISTANCES)],
                       segment, round(power[best], 6), delta[best],
                       round(abs(k+delta[best]-target), 6), *flags)


def summary(rows):
    for arm in ("steady", "gap"):
        group = [r for r in rows if r["arm"] == arm]
        if len({(r["id"], r["segment"]) for r in group}) != len(group) or len(group) != 896:
            raise ValueError("Invalid segment count")
        for key in ("active8", "anchor8", "active12", "anchor12"):
            live = [r for r in group if int(r[key])]
            yield (arm, key, len(group), len(live), sum(abs(int(r["offset"])) <= 1 for r in live),
                   sum(float(r["distance_from_target"]) <= 1 for r in live))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    if parser.parse_args().trace:
        emit(HEADER, trace())
    else:
        emit(("arm", "mask", "segments", "active", "near_primary", "near_target"),
             summary(read(RESULTS/"anchor-trace.csv")))
