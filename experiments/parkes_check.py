"""F31. Repeat the edge comparison on 10 additional PSRFITS observations."""

import argparse
import csv
from pathlib import Path
import sys

import numpy as np

from experiments.p595 import profiles, verified_prefix
from experiments.subband_edges import BANDS
from experiments.vela_returns import row_checks

DM = {"J0835-4510": 67.7, "J1644-4559": 478.8}


def score(source, utc, rows, dt):
    use = rows[rows["TSUBINT"] >= 10]
    if not len(use):
        raise ValueError("No usable rows")
    for band in BANDS:
        freq = 704.5 + 128*band + np.arange(128)
        measurements = [row_checks(row, dt, freq, freq[63], DM[source]) for row in use]
        available, ok, control, strong = np.sum(measurements, axis=0)
        for side in ("low", "high"):
            for distance in (0, 1, 8):
                j = distance if side == "low" else 127-distance
                yield (source, utc[:10], band, side, distance, freq[j], len(use),
                       round(float(use["TSUBINT"].sum()), 4), available[j], strong[j],
                       ok[j], control[j], int(2*strong[j] > len(use)),
                       int(2*ok[j] > len(use)), int(2*control[j] > len(use)))


def visits(alternate=False):
    with open("results/parkes-visits.csv") as stream:
        for r in csv.DictReader(stream):
            # The listed Dec 3 file differs from the earliest eligible file that date.
            if (r["file"] == "105062127") == alternate:
                yield r


def observations(download=False, alternate=False):
    for r in visits(alternate):
        path = Path("data/parkes-check")/(r["file"]+".prefix")
        verified_prefix(path, int(r["collection"]), int(r["file"]), r["sha256"],
                        int(r["prefix_bytes"]), download)
        rows, dt, total = profiles(path, r["source"], r["utc"])
        if total != 5:
            raise ValueError("Expected five recorded rows")
        yield r, rows, dt


def study(download=False, alternate=False):
    for r, rows, dt in observations(download, alternate):
        yield from score(r["source"], r["utc"], rows, dt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--alternate", action="store_true", help="Score the earlier Dec 3 file alone")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "date", "band", "edge", "steps_in", "mhz", "rows", "seconds",
                     "available", "correlated", "matched", "shifted", "shape_only", "detected", "control"))
    writer.writerows(study(args.download, args.alternate))
