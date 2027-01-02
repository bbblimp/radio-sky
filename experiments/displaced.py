"""F71. Choose between existing masks using only local power around the first winner."""

import argparse
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from experiments.anchor import validate
from experiments.nearby import Comparison, evaluate
from experiments.refinement_scores import RESULTS, emit, read
from experiments.switch import TW, draw, expected, index, rules
from experiments.switch_power import FFT, N, PHASE, ROOT

METRICS = ("id", "aligned", "displaced", "peak", "five")
METHODS = ("original", "anchor", "peak", "five")
HEADER = ("sample", "arm", "span", "when", "reference", "policy", "n", "controls",
          "before_extras", "after_extras", "before_raw", "after_raw", "before_coincident",
          "after_coincident", "excluded", "before", "after", "gain", "loss")


def ratios(power, k):
    offsets = np.arange(-96, 97)
    peak = k+offsets[power[:, (k+offsets) % FFT].argmax(axis=1)]
    z = power[np.arange(16)[:, None], (peak[:, None]+np.arange(-2, 3)) % FFT]
    aligned = (abs(peak-k) <= 1) & (z[:, 2] > 12)
    displaced = (abs(peak-k) > 2) & (z[:, 2] > 8)
    def ratio(p):
        return round(float(p[displaced].sum()/np.median(p[aligned])), 9) if aligned.sum() >= 10 else ""
    return aligned.sum(), displaced.sum(), ratio(z[:, 2]), ratio(z.sum(axis=1))


def measure(r):
    idx = int(r["id"])
    with (ROOT/"inputs.bin").open("rb") as f:
        f.seek(idx*N//4)
        v = 2.*np.unpackbits(np.frombuffer(f.read(N//4), dtype=np.uint8), bitorder="little")-1
    x = (v[::2]+1j*v[1::2])/np.sqrt(2)
    k = int(r["primary_bin"])
    z = (x*np.exp(PHASE*float(r["primary_rate"]))).reshape(16, FFT)
    power = abs(np.fft.fft(z, axis=1))**2/FFT
    if abs(power[:, k].sum()-float(r["primary_score"])) > .002:
        raise ValueError(f"Changed primary at {idx}")
    return idx, *ratios(power, k)


def choose(metric, policy):
    if policy in ("original", "anchor"):
        return policy
    if int(metric["aligned"]) < 10:
        return "original"
    return "original" if float(metric[policy]) >= 2 else "anchor"


def validate_metrics(metrics, ncases):
    if len(metrics) != ncases:
        raise ValueError("Incomplete powers")
    for i, r in enumerate(metrics):
        n, d = int(r["aligned"]), int(r["displaced"])
        if (int(r["id"]) != i or min(n, d) < 0 or n+d > 16 or
                any((n >= 10) != bool(r[m]) or r[m] and not 0 <= float(r[m]) < np.inf
                    for m in ("peak", "five"))):
            raise ValueError("Invalid displacement")


def inputs():
    original, anchor, metrics = [read(RESULTS/f) for f in
                                 ("switch-scores.csv", "anchor-switch-scores.csv", "displaced.csv")]
    validate(original, anchor)
    cases = expected()
    validate_metrics(metrics, len(cases))
    return {m: index([a if choose(t, m) == "original" else b
                     for a, b, t in zip(original, anchor, metrics)], cases) for m in METHODS}


def study():
    groups = inputs()
    report = rules()
    result = defaultdict(Comparison)
    for label, group in groups["original"].items():
        ratio, arm, target, span = label
        if not span:
            continue
        for key, r in group.items():
            p = draw(*key)
            sample = "TW" if p.key in TW else "FG"
            control = ratio, arm, "none", 0
            times = {"mid": 0.}
            if span != 16:
                times["active"] = p.time
            for when, t in times.items():
                scores = {m: evaluate(g[label][key], g[control][key], report, t) for m, g in groups.items()}
                for ref in METHODS[:2]:
                    for policy in METHODS[2:]:
                        result[sample, arm, span, when, ref, policy].add(
                            r["id"], groups[ref][control][key]["id"], (scores[ref], scores[policy]))
    return result


def summary(data):
    for key, trial in data.items():
        yield *key, *trial.counts()


def comparisons(data):
    for (name, arm, span, when, ref, method), trial in data.items():
        yield (f"{name} {arm} {span} segments {when} {ref} vs {method}", len(trial.ids), *trial.paired())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--measure", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    if args.measure:
        with ProcessPoolExecutor(max_workers=args.jobs) as pool:
            emit(METRICS, pool.map(measure, read(RESULTS/"switch-scores.csv"), chunksize=4))
    else:
        emit(HEADER, summary(study()))
