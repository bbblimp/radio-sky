"""Verify all intermittent pairs and keep every winning peak for rescoring."""

from math import isfinite

from experiments.interruption_inputs import REACH, RESERVE, ROOT, Trial, directory, prepare
from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, emit, read
from experiments.track_scores import FIT_FIELDS, methods, selections

OFFSETS = tuple(f"offset{i}" for i in range(16))
FIELDS = (*FIT_FIELDS, *OFFSETS)
FAR = ("active12", "active8", *(f"far{i}" for i in range(16)))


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
            or (len(offsets) < 4 and any(peaks[m] != peaks["track"] for m in peaks if m.startswith("local")))):
        raise ValueError(f"Inconsistent mask at {idx}")
    values = [est[k] for k in FIELDS]
    if "reach12" in peaks:
        a, b = int(est["active12"]), int(est["active8"])
        far = [est[k] for k in FAR[2:]]
        if (a < 0 or a & ~b or b != sum(1 << i for i, v in enumerate(far) if v)
                or any(abs(int(v)) > 96 for v in far if v)
                or any(est[k] and not (a & (1 << i)) for i, k in enumerate(OFFSETS))
                or (a.bit_count() < 4 and peaks["reach12"] != peaks["track"])
                or (b.bit_count() < 4 and peaks["reach8"] != peaks["track"])):
            raise ValueError(f"Inconsistent wide measurement at {idx}")
        values.extend(est[k] for k in FAR)
    return values


def table(root=ROOT):
    trials = list(prepare(root, verify=True))
    meta = read(root/"inputs.csv")
    if len(trials) != {ROOT: 2535, REACH: 2193, RESERVE: 850}[root] or len(meta) != len(trials):
        raise ValueError("Unexpected trial count")
    for r, t in zip(meta, trials):
        if tuple(r.values()) != tuple("" if v is None else str(v) for v in t):
            raise ValueError("Trial labels changed")
    estimates = iter(read(root/"estimates.csv"))
    previous = {} if root == RESERVE else {
        int(r["placement"]): r for r in read(RESULTS/"fit-scores.csv") if r["case"] == "noise"}
    for idx, t, peaks in selections(trials, threshold(), root):
        if idx >= len(trials):
            old = previous.pop(t.placement)
            for m in ("primary", "track", "fit"):
                if peaks[m] != tuple(float(old[m+"_"+k]) for k in ("rate", "bin", "score")):
                    raise ValueError("F42 noise replay changed")
            t = Trial("noise", "noise", t.placement, "none", "none", None, None, None, None)
        values = (verify_fit(idx, peaks, next(estimates, None)) if len(peaks) > 1
                  else [""]*(len(FIELDS)+(len(FAR) if root != ROOT else 0)))
        for m in methods(root):
            values.extend(peaks.get(m, ("", "", "")))
        yield idx, *t, *values
    if previous or next(estimates, None) is not None:
        raise ValueError("Incomplete replay")


if __name__ == "__main__":
    root = directory()
    extra = FAR if root != ROOT else ()
    emit(("id", *Trial._fields, *FIELDS, *extra,
          *(m+"_"+k for m in methods(root) for k in ("rate", "bin", "score"))), list(table(root)))
