"""Verify all intermittent pairs and keep every winning peak for rescoring."""

from math import isfinite

from experiments.interruption_inputs import ROOT, Trial, prepare
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, emit, read
from experiments.track_scores import FIT_FIELDS, LOCAL_METHODS, selections

OFFSETS = tuple(f"offset{i}" for i in range(16))
FIELDS = (*FIT_FIELDS, *OFFSETS)


def verify_fit(idx, peaks, est):
    if est is None or int(est["id"]) != idx:
        raise ValueError(f"Missing estimate {idx}")
    coeff = [float(est[k]) for k in ("a", "b", "c")]
    offsets = [int(est[k]) for k in OFFSETS if est[k]]
    if (len(offsets) != int(est["used"]) or any(abs(x) > 32 for x in offsets)
            or any(not isfinite(x) or abs(x) > 64 for x in coeff)
            or est["fitted"] not in ("0", "1")
            or (est["fitted"] == "1" and len(offsets) < 8)
            or (est["fitted"] == "0" and (any(coeff) or peaks["fit"] != peaks["track"]))
            or (len(offsets) < 4 and not peaks["local3"] == peaks["local5"] == peaks["track"])):
        raise ValueError(f"Inconsistent mask at {idx}")
    return [est[k] for k in FIELDS]


def table():
    trials = list(prepare(verify=True))
    meta = read(ROOT/"inputs.csv")
    if len(trials) != 2535 or len(meta) != len(trials):
        raise ValueError("Unexpected trial count")
    for r, t in zip(meta, trials):
        if tuple(r.values()) != tuple("" if v is None else str(v) for v in t):
            raise ValueError("Trial labels changed")
    estimates = iter(read(ROOT/"estimates.csv"))
    previous = {int(r["placement"]): r for r in read(RESULTS/"fit-scores.csv")
                if r["case"] == "noise"}
    for idx, t, peaks in selections(trials, threshold(), ROOT):
        if idx >= len(trials):
            old = previous.pop(t.placement)
            for m in ("primary", "track", "fit"):
                if peaks[m] != tuple(float(old[m+"_"+k]) for k in ("rate", "bin", "score")):
                    raise ValueError("F42 noise replay changed")
            t = Trial("noise", "noise", t.placement, "none", "none", None, None, None, None)
        values = (verify_fit(idx, peaks, next(estimates, None)) if len(peaks) > 1
                  else [""]*len(FIELDS))
        for m in LOCAL_METHODS:
            values.extend(peaks.get(m, ("", "", "")))
        yield idx, *t, *values
    if previous or next(estimates, None) is not None:
        raise ValueError("Incomplete replay")


if __name__ == "__main__":
    emit(("id", *Trial._fields, *FIELDS, *(m+"_"+k for m in LOCAL_METHODS
                                         for k in ("rate", "bin", "score"))), list(table()))
