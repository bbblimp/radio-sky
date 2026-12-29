"""Independent NumPy check of six GPU inputs from the transfer study."""

import numpy as np

from experiments.refinement_scores import STEP, emit, read
from experiments.track_reference import FFT, REACH, search, segment_offsets
from experiments.transfer_inputs import KEYS, N, ROOT, SAMPLE_RATE, expected, time_axis
from experiments.transfer_scores import METHODS


def verify():
    # One case per recording. Exercise each ratio on a continuous signal and a burst.
    cases = dict(zip(KEYS, ((4, "corner", "full", 16), (4, "centre", "centre", 2),
                            (16, "fade", "full", 16), (16, "start", "start", 4),
                            (64, "ripple", "full", 16), (64, "centre", "centre", 8))))
    gpu = {(int(r["id"]), r["method"]): r for r in read(ROOT/"transfer.csv")}
    masks = {int(r["id"]): r for r in read(ROOT/"estimates.csv")}
    with (ROOT/"inputs.bin").open("rb") as f:
        for idx, c in enumerate(expected()):
            if c.placement or cases.get(c.source) != (c.ratio, c.neighbour, c.target, c.span):
                continue
            del cases[c.source]
            f.seek(idx*N//4)
            raw = np.frombuffer(f.read(N//4), dtype=np.uint8)
            v = 2.*np.unpackbits(raw, bitorder="little")-1
            x = (v[::2]+1j*v[1::2])/np.sqrt(2)
            first = gpu[idx, "primary"]
            tick, k = int(first["fine_tick"]), int(first["fine_bin"])
            z = x*np.exp(-1j*np.pi*STEP*tick*time_axis(N, SAMPLE_RATE)**2)
            powers = abs(np.fft.fft(z.reshape(-1, FFT), axis=1))**2/FFT
            offsets = {}
            for minimum in (8, 12):
                values = segment_offsets(powers, k, 96, minimum)
                active = sum(1 << j for j in np.flatnonzero(np.isfinite(values)))
                if active != int(masks[idx][f"active{minimum}"]):
                    raise ValueError("Changed segment eligibility")
                offsets[f"reach{minimum}"] = values
            offsets["local5"] = segment_offsets(powers, k)
            peaks, _ = search(x, REACH, offsets)
            for method in METHODS:
                r = gpu[idx, method]
                for stage, (tick, k, value) in zip(("coarse", "fine"), peaks[method]):
                    actual = r[stage+"_score"]
                    if (tick != int(r[stage+"_tick"]) or k != int(r[stage+"_bin"])
                            or abs(value-float(actual)) > .002):
                        raise ValueError(f"GPU mismatch at {idx}, {stage}, {method}")
                    yield idx, c.source, method, stage, tick, k, round(value, 8), actual
    if cases:
        raise ValueError("Missing reference input")


if __name__ == "__main__":
    emit(("id", "source", "method", "stage", "tick", "bin", "numpy", "gpu"), verify())
