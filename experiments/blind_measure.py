"""F74. Extract both PG replays. Use CPU powers for per-report timing and policy choice."""

import argparse
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.anchor import validate
from experiments.blind_inputs import ROOT, expected
from experiments.burst_time import strongest
from experiments.displaced import ratios
from experiments.refinement_scores import RESULTS, emit, peak, read
from experiments.switch import rules
from experiments.switch_power import FFT, N, PHASE
from experiments.third_slot import FIELDS as THIRD, extract as new_reports
from experiments.track_reference import anchor_offsets, keep, segment_offsets
from experiments.transfer import index
from experiments.transfer_scores import FIELDS, extract

MASKS = ("original", "anchor")
HEADER = ("mask", *FIELDS, "third_rate", "third_bin", "third_score")
TIMES = ("id", "aligned", "displaced", "peak", "five",
         *(m+"_"+k for m in MASKS for k in ("second_time", "third_time")))


def scores():
    for anchor, mask in enumerate(MASKS):
        rows = [dict(zip(FIELDS, ("" if v is None else str(v) for v in r)))
                for r, _ in extract(ROOT, expected, bool(anchor))]
        third = {s[0]: dict(zip(THIRD, s)) for s in
                 new_reports(ROOT, rows, "third" if anchor else "plain-third")}
        for r in rows:
            more = third.get(r["id"])
            yield mask, *r.values(), *(peak(more, "fine") if more else ("", "", ""))


def inputs():
    rows = read(RESULTS/"blind-scores.csv")
    cases = expected()
    if [r["mask"] for r in rows] != [m for m in MASKS for _ in cases]:
        raise ValueError("Incomplete mask comparison")
    before, after = rows[:len(cases)], rows[len(cases):]
    validate(before, after)
    for group in (before, after):
        index(group, cases)
    return list(zip(before, after))


def measure(item):
    (original, anchored), rule = item
    i = int(original["id"])
    with (ROOT/"inputs.bin").open("rb") as f:
        f.seek(i*N//4)
        v = 2.*np.unpackbits(np.frombuffer(f.read(N//4), dtype=np.uint8), bitorder="little")-1
    x = (v[::2]+1j*v[1::2])/np.sqrt(2)
    k = int(original["primary_bin"])
    rate = float(original["primary_rate"])
    z = (x*np.exp(PHASE*rate)).reshape(16, FFT)
    power = abs(np.fft.fft(z, axis=1))**2/FFT
    if abs(power[:, k].sum()-float(original["primary_score"])) > .002:
        raise ValueError("Different primary power")
    offset12 = segment_offsets(power, k, 96, 12)
    times = []
    cache = {}
    for r in (original, anchored):
        selected = rule.reports(r)
        if len(selected) < 2:
            times.extend(("", ""))
            continue
        second = selected[1]
        for m in (second, "third"):
            if not r[m+"_score"]:
                times.append("")
                continue
            other, drift = int(r[m+"_bin"]), float(r[m+"_rate"])
            def mask(track, mode, local=None):
                delta = (other-int(r[track+"_bin"])+FFT//2) % FFT-FFT//2
                return keep(np.array([delta]), float(r[track+"_rate"])-drift, mode, local=local)[:, 0]
            if m == "third":
                valid = mask("primary", "track") & mask(second, "track")
            else:
                offsets = segment_offsets(power, k, 96, int(m[5:]))
                if r["mask"] == "anchor":
                    offsets = anchor_offsets(offsets, offset12)
                if sum(1 << j for j in np.flatnonzero(np.isfinite(offsets))) != int(r["active"+m[5:]]):
                    raise ValueError("Changed segment mask")
                valid = mask("primary", m, offsets)
            if (other, drift) not in cache:
                kernel = np.exp(-2j*np.pi*other*np.arange(FFT)/FFT)
                voltage = (x*np.exp(PHASE*drift)).reshape(16, FFT)
                cache[other, drift] = abs((voltage*kernel).sum(axis=1))**2/FFT
            powers = cache[other, drift]*valid
            if abs(powers.sum()-float(r[m+"_score"])) > .002:
                raise ValueError(f"Power mismatch at {i} {m}")
            times.append(strongest(powers)[0])
    return i, *ratios(power, k), *times


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--times", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.times:
        rule = rules()
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            emit(TIMES, pool.map(measure, ((r, rule) for r in inputs()), chunksize=4))
    else:
        emit(HEADER, scores())
