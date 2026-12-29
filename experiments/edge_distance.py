"""F39. Match every edge channel against an equally distant interior channel."""

import csv
import sys

import numpy as np

from experiments.parkes_check import BANDS, DM, observations, row_checks

METHODS = ("central", "edge", "interior")
STEPS = range(17)


def pair(side, d):
    if side not in ("low", "high") or d not in STEPS:
        raise ValueError("Invalid subband position")
    ref, outer = (31, d) if side == "low" else (96, 127-d)
    return ref, outer, 2*ref-outer


def measure(info, rows, dt, dm=None):
    source = info["source"]
    if dm is None:
        dm = DM[source]
    use = rows[rows["TSUBINT"] >= 10]
    if not len(use):
        raise ValueError("No usable rows")
    for band in BANDS:
        freq = 704.5 + 128*band + np.arange(128)

        def counts(ref):
            return np.sum([row_checks(row, dt, freq, freq[ref], dm) for row in use], axis=0)

        central = counts(63)
        for side in ("low", "high"):
            local = counts(pair(side, 0)[0])
            for d in STEPS:
                ref, outer, inner = pair(side, d)
                fields = []
                for data, j in ((central, outer), (local, outer), (local, inner)):
                    available, matched, shifted, correlated = data[:, j]
                    if available != len(use):
                        raise ValueError(f"Incomplete pair in {info['file']}, band {band}, channel {j}")
                    fields.extend((matched, shifted, correlated, int(2*matched > len(use))))
                yield (info["file"], source, info["utc"][:10], band, side, d, freq[outer],
                       freq[ref], freq[inner], len(use), *fields)


def study():
    for alternate in (False, True):
        with open("results/parkes-"+("alternate" if alternate else "check")+".csv") as f:
            expected = {(r["source"], r["date"], r["band"], r["edge"], r["steps_in"]):
                        tuple(r[k] for k in ("matched", "shifted", "correlated", "detected"))
                        for r in csv.DictReader(f)}
        for info, rows, dt in observations(alternate=alternate):
            for result in measure(info, rows, dt):
                if result[5] in (0, 1, 8):
                    key = tuple(map(str, result[1:6]))
                    if expected.pop(key) != tuple(map(str, result[10:14])):
                        raise ValueError(f"F31 mismatch at {key}")
                yield int(alternate), *result
        if expected:
            raise ValueError("Missing F31 cases")


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("alternate", "file", "source", "date", "band", "side", "steps_in", "edge_mhz",
                  "ref_mhz", "interior_mhz", "rows", *(m+"_"+k for m in METHODS
                  for k in ("matched", "shifted", "correlated", "detected"))))
    out.writerows(study())
