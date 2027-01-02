"""Independent double-precision check of primary and secondary searches."""

import argparse
import csv
import sys

import numpy as np

from experiments.drift_search import FFT, N, SAMPLE_RATE, time_axis
from experiments.refinement_scores import STEP, read
from experiments.track_inputs import FIT, HALF, ROOT, WIDTH
from experiments.track_scores import INTERRUPTIONS, REACH, methods

SEGMENTS = N//FFT
EDGES = (np.arange(SEGMENTS+1)*FFT-N/2)/SAMPLE_RATE


def fit_offsets(power, centre):
    offsets = np.arange(-32, 33)
    window = power[:, (centre+offsets) % FFT]
    which = np.flatnonzero(window.max(axis=1) > 12)
    if len(which) >= 8 and which[0] < 4 and which[-1] >= 12:
        times = (EDGES[:-1]+EDGES[1:])/(2*HALF)
        measured = offsets[window[which].argmax(axis=1)]
        coeff = np.polynomial.polynomial.polyfit(times[which], measured, deg=2)
        if np.max(abs(coeff)) <= 64:
            return len(which), 1, *coeff
    return len(which), 0, 0., 0., 0.


def segment_offsets(power, centre, radius=32, minimum=12):
    offsets = np.arange(-radius, radius+1)
    window = power[:, (centre+offsets) % FFT]
    return np.where(window.max(axis=1) > minimum, offsets[window.argmax(axis=1)], np.nan)


def keep(delta, residual, method, coeff=None, local=None):
    """Compute (segment, bin) eligibility from the two ends of each line segment."""
    if method in ("narrow", "fixed"):
        return np.broadcast_to(abs(delta) > (3 if method == "narrow" else 160),
                               (SEGMENTS, len(delta)))
    ends = EDGES*residual/WIDTH
    margin = 20 if method == "wide" else 3
    if method == "fit":
        ends += np.polynomial.polynomial.polyval(EDGES/HALF, coeff)
        margin += abs(coeff[-1])/SEGMENTS**2
    low = np.minimum(ends[1:], ends[:-1])
    high = np.maximum(ends[1:], ends[:-1])
    if method in ("local3", "local5", "reach12", "reach8"):
        if np.isfinite(local).sum() >= 4:
            margin = 3 if method == "local3" else 5
            low += local
            high += local
        method = "track"
    use = (delta < low[:, None]-margin) | (delta > high[:, None]+margin)
    use[~np.isfinite(low)] = True
    if method == "sweep":
        return np.broadcast_to(use.all(axis=0), use.shape)
    if method not in ("track", "wide", "fit"):
        raise ValueError(method)
    return use


def anchor_offsets(offsets, strong):
    """F67. Test support using the 12-power measurements in both passes."""
    if np.count_nonzero(abs(strong) <= 1) < 10:
        return offsets
    return np.where(abs(offsets) <= 2, offsets, np.nan)


def search(x, root, expected_offsets=None, anchor=False):
    """Share a spectrum only among methods requesting the same trial tick."""
    phase = -1j*np.pi*STEP*time_axis(N, SAMPLE_RATE)**2

    def power(tick):
        signal = x*np.exp(phase*tick)
        return abs(np.fft.fft(signal.reshape(SEGMENTS, FFT), axis=1))**2/FFT

    def scan(requested, bright=None, coeff=None):
        if bright:
            # Includes the maximum 0.40 Hz/s drift difference and 3 x 64 fit bounds.
            delta = np.arange(-384, 385)
            indices = (bright[1]+delta) % FFT
        best = {}

        def evaluate(tick, selected):
            p = power(tick)
            total = p.sum(axis=0)
            for method in selected:
                if bright:
                    mask = keep(delta, (bright[0]-tick)*STEP, method, coeff, local.get(method))
                    total[indices] = (mask*p[:, indices]).sum(axis=0)
                k = total.argmax()
                if method not in best or total[k] > best[method][2]:
                    best[method] = tick, k, total[k]

        for tick in range(-160, 161, 16):
            evaluate(tick, requested)
        coarse = best.copy()
        for tick in range(-160, 161):
            selected = [m for m in requested if 0 < abs(tick-coarse[m][0]) <= 16]
            if selected:
                evaluate(tick, selected)
        return {m: (coarse[m], best[m]) for m in requested}

    peaks = scan(["primary"])
    first = peaks["primary"][1]
    fit, local = (), {}
    if root in (FIT, INTERRUPTIONS, REACH):
        spectrum = power(first[0])
        fit = fit_offsets(spectrum, first[1])
        if expected_offsets:
            for method, expected in expected_offsets.items():
                radius, minimum = (96, int(method[5:])) if method.startswith("reach") else (32, 12)
                local[method] = segment_offsets(spectrum, first[1], radius, minimum)
                if anchor and method.startswith("reach"):
                    local[method] = anchor_offsets(local[method], segment_offsets(spectrum, first[1], 96, 12))
                np.testing.assert_equal(local[method], expected)
    peaks.update(scan(methods(root)[1:], first, fit[2:]))
    return peaks, fit


def verify(root):
    # First placement on the first recording, including exact midpoint overlap.
    wanted = {("256", "cross0"), ("256", "cross8"), ("256", "parallel8"),
              ("4096", "bright"), ("4096", "cross8"), ("4096", "parallel8")}
    if root == FIT:
        wanted = {(key, energy, b) for key, energy in (("PG0009", "4096"), ("FG00091", "1024"))
                  for b in (0, 4, 16)}
    if root in (INTERRUPTIONS, REACH):
        wanted = {"straight", "curve", "centre", "start", "fade", "corner", "ripple"}
    if root in (FIT, INTERRUPTIONS, REACH):
        estimates = {int(r["id"]): r for r in read(root/"estimates.csv")}
    saved = {(int(r["id"]), r["method"]): r for r in read(root/(root.name+".csv"))}
    with (root/"inputs.bin").open("rb") as f:
        for idx, r in enumerate(read(root/"inputs.csv")):
            if root in (INTERRUPTIONS, REACH):
                if r["source"] != ("PG0009" if root == REACH else "FG00091") or r["target"] != "full":
                    continue
                pair = r["neighbour"]
            elif root == FIT:
                if r["case"] != "cross8":
                    continue
                pair = r["source"], r["energy"], abs(int(r["bend"]))
            else:
                if r["source"] != "FG00091":
                    continue
                pair = r["energy"], r["case"]
            if r["placement"] != "0" or pair not in wanted:
                continue
            wanted.remove(pair)
            f.seek(idx*N//4)
            data = np.frombuffer(f.read(N//4), dtype=np.uint8)
            v = 2.*np.unpackbits(data, bitorder="little")-1
            expected = {}
            if root in (INTERRUPTIONS, REACH):
                est = estimates[idx]
                offsets = np.array([float(est[f"offset{i}"] or "nan") for i in range(16)])
                expected["local5"] = offsets
                if root == INTERRUPTIONS:
                    expected["local3"] = offsets
                else:
                    for level in (12, 8):
                        active = int(est[f"active{level}"])
                        expected[f"reach{level}"] = np.array([
                            float(est[f"far{i}"]) if active & (1 << i) else np.nan for i in range(16)])
            peaks, fit = search((v[::2]+1j*v[1::2])/np.sqrt(2), root, expected)
            if fit:
                actual = [float(estimates[idx][k]) for k in ("used", "fitted", "a", "b", "c")]
                np.testing.assert_allclose(fit, actual, atol=1e-9, rtol=0)
            for m in methods(root):
                actual = saved[idx, m]
                for s, (tick, k, value) in zip(("coarse", "fine"), peaks[m]):
                    error = abs(value-float(actual[s+"_score"]))
                    if (tick != int(actual[s+"_tick"]) or k != int(actual[s+"_bin"])
                            or error > .002):
                        raise ValueError(f"GPU mismatch {idx} {m} {s} {tick} {k} {value}")
                    yield (idx, r.get("energy", "2048"), r.get("case", r.get("neighbour")),
                           m, s, tick, k, round(value, 8), actual[s+"_score"])
    if wanted:
        raise ValueError("Missing parity examples")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--fit", action="store_const", const=FIT, dest="root")
    group.add_argument("--interruptions", action="store_const", const=INTERRUPTIONS, dest="root")
    group.add_argument("--reach", action="store_const", const=REACH, dest="root")
    args = parser.parse_args()
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("id", "energy", "case", "method", "stage", "tick", "bin", "numpy", "gpu"))
    out.writerows(verify(args.root or ROOT))
