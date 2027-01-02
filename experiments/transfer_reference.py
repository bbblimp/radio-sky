"""Independent NumPy checks of GPU peaks for transfer, peak, spacing and gap searches."""

import argparse

import numpy as np

from experiments.refinement_scores import STEP, emit, read
from experiments.track_reference import FFT, REACH, search, segment_offsets
from experiments.transfer_inputs import KEYS, N, ROOT, SAMPLE_RATE, expected, time_axis
from experiments.transfer_scores import METHODS


def verify(mixture=False, nearby=False, spacing=False, gap=False, switch=False, anchor=False):
    # One case per recording. Exercise each ratio on a continuous signal and a burst.
    cases = dict(zip(KEYS, ((4, "corner", "full", 16), (4, "centre", "centre", 2),
                            (16, "fade", "full", 16), (16, "start", "start", 4),
                            (64, "ripple", "full", 16), (64, "centre", "centre", 8))))
    root, schedule = ROOT, expected
    if mixture:
        from experiments.mixture_inputs import KEYS as FG, ROOT as MIX, TEST_RATIOS, expected as trials, training
        from experiments.transfer_inputs import RATIOS, SHAPES

        root, schedule = MIX, trials
        train = sorted(training())
        test = [k for k in FG if k not in train]
        cases = {k: (RATIOS[j % 3], SHAPES[j], "none", 0) for j, k in enumerate(train)}
        for j, k in enumerate(test):
            kind = (SHAPES[j], "full", 16) if j < 5 else ("centre", "centre", 2 if j % 2 else 4)
            cases[k] = (TEST_RATIOS[j % 5], *kind)
    if switch:
        from experiments.switch_inputs import ARMS, ROOT as CHANGE, SOURCES, TW, expected as switched

        root, schedule = CHANGE, switched
        selected = {(k, 0, 16, arm, "burst", 2) for k, arm in zip((*SOURCES[:3], *TW[:4]), ARMS)}
    elif gap:
        from experiments.gap_inputs import ARMS, KEYS as TW, RATIOS, ROOT as GAP, expected as gaps

        root, schedule = GAP, gaps
        selected = {(k, j, RATIOS[j % 3], ARMS[(j+j//3) % 3], "burst", 2) for j, k in enumerate(TW)}
    elif spacing:
        from experiments.spacing_inputs import KEYS as FG, ROOT as SWEEP, expected as sweep

        root, schedule = SWEEP, sweep
        selected = set()
        for j, k in enumerate(FG):
            target, span = ("full", 16) if j % 4 < 2 else ("centre", 2)
            selected.add((k, j, 16, "gap" if j % 2 else "steady", target, span))
    elif nearby:
        from experiments.nearby_inputs import PEAKS, ROOT as LOCAL, expected as paired

        root, schedule = LOCAL, paired
        selected = {(k, j, 16, arm, target, span) for k in PEAKS
                    for j, arm, target, span in ((0, "far", "full", 16), (4, "far", "centre", 2),
                                                 (15, "parallel", "full", 16),
                                                 (29, "parallel", "centre", 2))}
    else:
        selected = {(k, 0, *trial) for k, trial in cases.items()}

    gpu = {(int(r["id"]), r["method"]): r for r in read(root/("anchor.csv" if anchor else root.name+".csv"))}
    masks = {int(r["id"]): r for r in read(root/("anchor-estimates.csv" if anchor else "estimates.csv"))}
    with (root/"inputs.bin").open("rb") as f:
        for idx, c in enumerate(schedule()):
            if c[:6] not in selected:
                continue
            selected.remove(c[:6])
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
                if anchor and np.count_nonzero(abs(segment_offsets(powers, k, 96, 12)) <= 1) >= 10:
                    values[abs(values) > 2] = np.nan
                active = sum(1 << j for j in np.flatnonzero(np.isfinite(values)))
                if active != int(masks[idx][f"active{minimum}"]):
                    raise ValueError("Changed segment eligibility")
                offsets[f"reach{minimum}"] = values
            offsets["local5"] = segment_offsets(powers, k)
            peaks, _ = search(x, REACH, offsets, anchor=anchor)
            for method in METHODS:
                r = gpu[idx, method]
                for stage, (tick, k, value) in zip(("coarse", "fine"), peaks[method]):
                    actual = r[stage+"_score"]
                    if (tick != int(r[stage+"_tick"]) or k != int(r[stage+"_bin"])
                            or abs(value-float(actual)) > .002):
                        raise ValueError(f"GPU mismatch at {idx}, {stage}, {method}")
                    yield idx, c.source, method, stage, tick, k, round(value, 8), actual
    if selected:
        raise ValueError("Missing reference input")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--anchor", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--mixture", action="store_true")
    group.add_argument("--nearby", action="store_true")
    group.add_argument("--spacing", action="store_true")
    group.add_argument("--gap", action="store_true")
    group.add_argument("--switch", action="store_true")
    emit(("id", "source", "method", "stage", "tick", "bin", "numpy", "gpu"),
         verify(**vars(parser.parse_args())))
