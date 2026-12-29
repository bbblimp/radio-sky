"""F36 paired recovery and extra reports from a second separated search."""

import csv
import sys

from experiments.neighbours import FIRST, fixtures, threshold
from experiments.refinement_scores import ROOT, cases, check, hit, peak, read

NOISE_START = FIRST+240


def separation(a, b):
    diff = abs(a-b)
    return min(diff, 65536-diff)


def verify():
    base = cases()
    added = read(ROOT/"neighbours.csv")
    for i, (key, case, j, packed, centre, rate) in enumerate(fixtures(), FIRST):
        if (list(added[i-FIRST].values()) != list(map(str, (i, key, case, j, centre, rate)))
                or packed.tobytes() != (ROOT/f"{i}.bin").read_bytes()):
            raise ValueError(f"New fixture changed at {i}")
    if len(base)+len(added) != NOISE_START or i+1 != NOISE_START:
        raise ValueError("Missing paired inputs")
    return base+added


def selections(cut):
    saved = read(ROOT/"fg.csv") + read(ROOT/"noise.csv")[4096:]
    stream = iter(read(ROOT/"backup.csv"))
    for idx in range(52, NOISE_START+4096):
        first = next(stream)
        check(first)
        if int(first["id"]) != idx or first["method"] != "primary":
            raise ValueError("Missing primary")
        if idx < FIRST or idx >= NOISE_START:
            prior = saved[idx-52 if idx < FIRST else idx-52-240]
            if any(peak(prior, s) != peak(first, s) for s in ("coarse", "fine")):
                raise ValueError(f"Previous GPU result changed at {idx}")
        main = peak(first, "fine")
        other = None
        if main[2] > cut:
            second = next(stream)
            check(second)
            other = peak(second, "fine")
            if (int(second["id"]) != idx or second["method"] != "backup"
                    or separation(main[1], other[1]) <= 160):
                raise ValueError("Invalid second peak")
        yield idx, main, other
    if next(stream, None) is not None:
        raise ValueError("Extra reports")


def study():
    inputs = verify()
    cut = threshold()
    if float((ROOT/"cut.txt").read_text()) != cut:
        raise ValueError("Inconsistent threshold")
    controls = {}
    for idx, main, extra in selections(cut):
        accepted = [p for p in (main, extra) if p is not None and p[2] > cut]
        if idx >= NOISE_START:
            if not accepted:
                continue  # The complete denominator is in drift-noise.csv.
            key, case, j = "check", "noise", idx-NOISE_START
            f = None
        else:
            f = inputs[idx]
            key, case, j = f["source"], f["case"], int(f["placement"])
        label = "f33" if idx < FIRST else "new" if idx < NOISE_START else "noise"
        truth = [""]*6
        if case in ("original", "interference", "bright"):
            controls[key, case, j] = accepted
        elif case != "noise":
            if label == "f33":
                control = controls[key, "interference" if case == "crowded" else "original", -1]
            else:
                control = controls[key, "bright", j]
            rate, centre = float(f["rate"]), float(f["centre"])
            def matches(candidates):
                return any(hit(rate, centre, p) for p in candidates)
            truth = [rate, centre, int(matches(control[:1])), int(matches(control)),
                     int(matches(accepted[:1]) and not matches(control[:1])),
                     int(matches(accepted) and not matches(control))]
        yield (label, key, case, j, *main, *(extra or ("", "", "")), len(accepted), *truth)


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("sample", "source", "case", "placement", "first_rate", "first_bin", "first_score",
                  "second_rate", "second_bin", "second_score", "reports", "rate", "centre",
                  "primary_absent", "both_absent", "primary_positive", "both_positive"))
    out.writerows(study())
