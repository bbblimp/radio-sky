"""Validate drift searches and score both members of each injected pair."""

from dataclasses import astuple
from math import isfinite

from experiments.neighbours import threshold
from experiments.refinement_scores import RESULTS, check, emit, hit, peak, read
from experiments.track_inputs import FIT, ROOT, Trial, directory, prepare
from experiments.interruption_inputs import REACH, RESERVE, ROOT as INTERRUPTIONS

MASKS = ("fixed", "narrow", "sweep", "track")
METHODS = ("primary", *MASKS)
FIT_METHODS = ("primary", "track", "wide", "fit")
LOCAL_METHODS = ("primary", "track", "fit", "local3", "local5")
REACH_METHODS = ("primary", "track", "fit", "local5", "reach12", "reach8")
FIT_FIELDS = ("used", "fitted", "a", "b", "c")


def methods(root):
    if root in (REACH, RESERVE):
        return REACH_METHODS
    if root == INTERRUPTIONS:
        return LOCAL_METHODS
    return FIT_METHODS if root == FIT else METHODS


def selections(trials, cut, root):
    n, saved = (root/"settings.txt").read_text().split()
    if int(n) != len(trials) or float(saved) != cut:
        raise ValueError("Stale run settings")
    noise = []
    if root in (ROOT, FIT, INTERRUPTIONS, REACH):
        noise = [r for r in read(RESULTS/"drift-noise.csv") if r["sample"] == "check"]
        if len(noise) != 4096:
            raise ValueError("Missing noise checks")
    stream = iter(read(root/(root.name+".csv")))
    for idx in range(len(trials)+len(noise)):
        j = idx-len(trials)
        trial = trials[idx] if j < 0 else Trial("noise", j, 0, "noise")
        peaks = {}
        for method in methods(root):
            r = next(stream, None)
            if r is None or int(r["id"]) != idx or r["method"] != method:
                raise ValueError(f"Missing {method} at {idx}")
            check(r)
            peaks[method] = peak(r, "fine")
            if method == "primary":
                if j >= 0 and (int(noise[j]["id"]) != j or any(
                        noise[j][s] != r[s+"_score"] for s in ("coarse", "fine"))):
                    raise ValueError(f"Noise replay changed at {j}")
                if peaks[method][2] <= cut:
                    break
        if j < 0 or len(peaks) > 1:
            yield idx, trial, peaks
    if next(stream, None) is not None:
        raise ValueError("Extra GPU rows")


def replay_key(t):
    if t.case.startswith("replay-"):
        return t.source, t.case.removeprefix("replay-"), t.placement
    if t.case in ("original", "noise"):
        return ("check" if t.case == "noise" else t.source), t.case, t.placement


def previous():
    data = {}
    for r in read(RESULTS/"neighbour-scores.csv"):
        if r["sample"] == "f33" and r["case"] != "original":
            continue
        def saved(label):
            return (float(r[label+"_rate"]), int(r[label+"_bin"]), float(r[label+"_score"]))
        pair = saved("first"), saved("second") if r["second_bin"] else None
        data[r["source"], r["case"], int(r["placement"])] = pair
    return data


def classify(t, accepted, control):
    """A target match counts only if absent without it. Require distinct peaks for a pair."""
    if t.weak_bin is None:
        return "", "", ""
    def matches(p):
        return hit(t.weak_rate, t.weak_bin, p)
    coincidence = any(map(matches, control))
    recovered = not coincidence and any(map(matches, accepted))
    both = ""
    if t.energy and not t.bend:
        both = int(recovered and any(matches(a) and hit(t.bright_rate, t.bright_bin, b)
                   for i, a in enumerate(accepted) for j, b in enumerate(accepted) if i != j))
    return int(coincidence), int(recovered), both


def table(trials, cut, root=ROOT):
    controls = {}
    prior = previous() if root == ROOT else {}
    fits = iter(read(root/"estimates.csv")) if root == FIT else iter(())
    replay = read(RESULTS/"curve-scores.csv") if root == FIT else []
    for idx, t, peaks in selections(trials, cut, root):
        key = replay_key(t) if root == ROOT else None
        if key and prior.pop(key) != (peaks["primary"], peaks.get("fixed")):
            raise ValueError(f"F36 replay changed at {key}")
        fields = []
        if root == FIT:
            if t.source.startswith("PG"):
                saved = replay[idx]
                if (t.source, str(t.placement), t.case, str(t.bend)) != (
                        saved["source"], saved["placement"], saved["case"], saved["bend"]):
                    raise ValueError(f"PG input changed at {idx}")
                for m in ("primary", "track"):
                    expected = tuple(float(saved[m+"_"+k] or 0) for k in ("rate", "bin", "score"))
                    if peaks.get(m, (0, 0, 0)) != expected:
                        raise ValueError(f"PG peak changed at {idx}")
            if len(peaks) > 1:
                fit = next(fits, None)
                if fit is None or int(fit["id"]) != idx:
                    raise ValueError("Missing curve estimate")
                coeff = [float(fit[k]) for k in ("a", "b", "c")]
                if (fit["fitted"] not in ("0", "1") or not 0 <= int(fit["used"]) <= 16
                        or any(not isfinite(x) or abs(x) > 64 for x in coeff)
                        or (fit["fitted"] == "1" and int(fit["used"]) < 8)
                        or (fit["fitted"] == "0" and (any(coeff) or peaks["fit"] != peaks["track"]))):
                    raise ValueError(f"Invalid fit or fallback at {idx}")
                fields.extend(fit[k] for k in FIT_FIELDS)
            else:
                fields.extend([""]*len(FIT_FIELDS))
        for method in methods(root):
            choice = ("primary",) if method == "primary" else ("primary", method)
            accepted = [peaks[m] for m in choice if m in peaks and peaks[m][2] > cut]
            group = (t.source, t.placement if t.energy else -1, t.energy, t.bend,
                     t.case.startswith("replay-"), method)
            if t.weak_bin is None:
                controls[group] = accepted
            fields.extend((*peaks.get(method, ("", "", "")), len(accepted),
                           *classify(t, accepted, controls[group])))
        yield idx, *astuple(t), t.crossing(), *fields
    if prior or next(fits, None) is not None:
        raise ValueError("Incomplete replay or unused fits")


if __name__ == "__main__":
    root = directory()
    fields = ("rate", "bin", "score", "reports", "absent", "positive", "both")
    extra = FIT_FIELDS if root == FIT else ()
    emit(("id", *Trial.__annotations__, "crossing", *extra, *(m+"_"+k for m in methods(root) for k in fields)),
         list(table(list(prepare(root, verify=True)), threshold(), root)))
