"""F30. Paired channel checks on subbands disjoint from F26."""

import csv
import sys

import numpy as np

from experiments.p595 import OBS, read_rows
from experiments.vela_returns import row_checks

BANDS = (*range(3), *range(8, 26))


def comparisons():
    for key in sorted(OBS, key=lambda k: OBS[k][1]):
        rows, dt, _ = read_rows(key, False)
        use = rows[rows["TSUBINT"] >= 10]
        for band in BANDS:
            freq = 704.5 + 128*band + np.arange(128)
            measured = [row_checks(row, dt, freq, freq[63]) for row in use]
            available, ok, control, strong = np.sum(measured, axis=0)
            for name, indices in (("low", (0, 1, 8)), ("high", (127, 126, 119))):
                for index, distance in zip(indices, (0, 1, 8)):
                    yield (key, OBS[key][1][:10], band, name, distance, freq[index], len(use),
                           available[index], strong[index], ok[index], control[index],
                           int(2*ok[index] > len(use)), int(2*control[index] > len(use)))


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("collection", "date", "band", "edge", "steps_in", "mhz", "rows", "available",
                     "correlated", "matched", "shifted", "detected", "control"))
    writer.writerows(comparisons())
