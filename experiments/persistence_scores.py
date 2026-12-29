"""Score each eight-block group once. Keep injected and control outcomes paired."""

import csv
import sys

import numpy as np

from experiments.persistence import CASES, GROUPS, METHODS, ROOT, calibrate, recordings

ALL = METHODS + ("split_sum",)
COLUMNS = ("set", "source", "case", "method", "n", "cut", "extra_cut", "candidates",
           "shuffled", "centres", "absent", "both", "positive_only", "gain_plain", "loss_plain",
           "gain_fixed", "loss_fixed", "gain_peak", "loss_peak")


def selection(scores, bins, thresholds):
    """-1 marks no report. The split method may return two different bins."""
    primary = np.where(scores > thresholds[:9], bins, -1)
    split = np.where(scores[:, [2, 8]] > thresholds[9:], bins[:, [2, 8]], -1)
    split[split[:, 0] == split[:, 1], 1] = -1
    reports = np.full((len(scores), len(ALL), 2), -1, dtype=int)
    reports[:, :9, 0] = primary
    reports[:, -1] = split
    return reports


def paired(positive, negative, truth):
    if np.any(truth < 0) or not np.isfinite(truth).all():
        raise ValueError("Invalid test frequencies")
    def hit(bins):
        return (abs(bins-truth[:, None, None]) <= .5).any(axis=2)
    a, b = hit(positive), hit(negative)
    keep = a & ~b
    for i in range(len(ALL)):
        # Split compares against plain sum, fixed sum and wide peak.
        rule = i % 3 if i < 9 else 2
        values = [a[:, i].sum(), b[:, i].sum(), (a[:, i] & b[:, i]).sum(), keep[:, i].sum()]
        for ref in (rule, 3 + rule, (i//3)*3 if i < 9 else 6):
            values += [(keep[:, i] & ~keep[:, ref]).sum(), (~keep[:, i] & keep[:, ref]).sum()]
        yield values


def scores(label, names, cuts):
    for key in names:
        with np.load(ROOT/f"{key}-original.npz") as ref:
            blank = selection(ref["scores"], ref["bins"], cuts)
            shuffle = selection(ref["shuffled"], ref["shuffled_bins"], cuts)
        for case in (("original",) if label == "calibration" else ("original", *CASES)):
            if case == "original":
                selected = blank
                stats = [[""]*10]*len(ALL)
            else:
                with np.load(ROOT/f"{key}-{case}.npz") as row:
                    selected = selection(row["scores"], row["bins"], cuts)
                    stats = list(paired(selected, blank, row["truth"]))
            for i, name in enumerate(ALL):
                count = (selected[:, i] >= 0).sum()
                shuffled = (shuffle[:, i] >= 0).sum() if case == "original" else ""
                if len(selected) != GROUPS:
                    raise ValueError("Unexpected exposure")
                yield (label, key, case, name, GROUPS, cuts[i], cuts[10] if i == 9 else "",
                       count, shuffled, *stats[i])


def study():
    names = [key for key, _ in recordings()]
    train, test, ref = names[:5], names[5:-1], names[-1:]
    frozen = np.loadtxt(ROOT/"frozen.txt")
    if not np.array_equal(frozen, calibrate(train, 40)):
        raise ValueError("Training scores do not reproduce the frozen cutoffs")
    yield from scores("calibration", train, frozen)
    yield from scores("frozen", test, frozen)
    yield from scores("equal", test, calibrate(test, 112))
    yield from scores("reference", ref, frozen)


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(COLUMNS)
    writer.writerows(study())
