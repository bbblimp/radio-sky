"""F70. Independently recover the 16 segment contributions of a reported secondary."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.anchor import pooled
from experiments.drift_search import FFT, N, SAMPLE_RATE, time_axis
from experiments.refinement_scores import RESULTS, emit, read
from experiments.switch_inputs import ROOT, expected
from experiments.track_reference import anchor_offsets, keep, segment_offsets
from experiments.transfer import index
from experiments.transfer_scores import FIELDS, extract

HEADER = ("id", "branch", "used", *(f"p{j}" for j in range(16)))
PHASE = -1j*np.pi*time_axis(N, SAMPLE_RATE)**2


def accepted():
    rows = read(RESULTS/"anchor-switch-scores.csv")
    index(rows, expected())
    rule = pooled(read(RESULTS/"mixture-scores.csv"))
    for r in rows:
        peaks = rule.reports(r)
        if len(peaks) == 2:
            yield r, peaks[1]


def profile(item):
    r, m = item
    idx = int(r["id"])
    with (ROOT/"inputs.bin").open("rb") as f:
        f.seek(idx*N//4)
        v = 2.*np.unpackbits(np.frombuffer(f.read(N//4), dtype=np.uint8), bitorder="little")-1
    x = (v[::2]+1j*v[1::2])/np.sqrt(2)
    k, rate = int(r["primary_bin"]), float(r["primary_rate"])
    other, drift = int(r[m+"_bin"]), float(r[m+"_rate"])
    corrected = (x*np.exp(PHASE*rate)).reshape(16, FFT)
    power = abs(np.fft.fft(corrected, axis=1))**2/FFT
    offsets = segment_offsets(power, k, 96, int(m[5:]))
    offsets = anchor_offsets(offsets, segment_offsets(power, k, 96, 12))
    if sum(1 << j for j in np.flatnonzero(np.isfinite(offsets))) != int(r["active"+m[5:]]):
        raise ValueError(f"Different mask at {idx}")
    delta = (other-k+FFT//2) % FFT-FFT//2
    valid = keep(np.array([delta]), rate-drift, m, local=offsets)[:, 0]
    kernel = np.exp(-2j*np.pi*other*np.arange(FFT)/FFT)
    voltage = (x*np.exp(PHASE*drift)).reshape(16, FFT)
    powers = abs((voltage*kernel).sum(axis=1))**2/FFT*valid
    if abs(powers.sum()-float(r[m+"_score"])) > .002:
        raise ValueError(f"Power mismatch at {idx}")
    return (idx, m, sum(1 << j for j in np.flatnonzero(valid)), *np.round(powers, 8))


def profiles(jobs):
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        yield from pool.map(profile, accepted(), chunksize=4)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", choices=("baseline", "anchor", "powers"))
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.table == "powers":
        emit(HEADER, profiles(args.jobs))
    else:
        emit(FIELDS, (r for r, _ in extract(ROOT, expected, anchor=args.table == "anchor")))
