"""F26. Check channel-by-channel repeatability of a known dispersed pulse."""

import csv
import sys

import numpy as np

from experiments.dispersion import K_DM
from experiments.p595 import OBS, read_rows
from experiments.vela import delays

FREQ = np.arange(1200.5, 1712.0, 1)
REF = 1404.5
DM = 67.7
BINS = 1024


def match(lag, score, expected):
    # Each observation is folded. A lag can wrap across the end of a rotation.
    error = (lag-expected + BINS/2) % BINS - BINS/2
    return (score >= .8) & (abs(error) <= 4)


def row_checks(row, dt, freq=FREQ, ref=REF, dm=DM):
    grid = row["DAT_FREQ"].astype(float)
    channels = np.flatnonzero((grid >= freq[0]) & (grid <= freq[-1]))
    if not np.array_equal(grid[channels], freq):
        raise ValueError("Channel grid changed")
    def scale(field):
        return row[field].reshape(4, -1)[:2, channels, None]
    data = row["DATA"][:2, channels].astype(float)
    profiles = (data*scale("DAT_SCL") + scale("DAT_OFFS")).sum(axis=0)
    if profiles.shape != (len(freq), BINS):
        raise ValueError("Unexpected pulse grid")
    available = ((row["DAT_WTS"][channels] > 0) & np.isfinite(profiles).all(axis=1)
                 & (np.ptp(profiles, axis=1) > 0))
    reference, = np.flatnonzero(freq[available] == ref)
    lag, score = delays(profiles[available], reference)
    expected = K_DM*dm*(freq[available]**-2 - ref**-2)/dt
    ok, control, strong = np.zeros((3, len(freq)), dtype=bool)
    strong[available] = score >= .8
    ok[available] = match(lag, score, expected)
    control[available] = match(lag, score, expected+BINS/4)
    return available, ok, control, strong


def visits():
    for key in sorted(OBS, key=lambda k: OBS[k][1]):
        rows, dt, _ = read_rows(key, False)
        use = rows[rows["TSUBINT"] >= 10]
        if not len(use):
            raise ValueError("No eligible rows")
        available, ok, control, strong = np.sum([row_checks(row, dt) for row in use], axis=0)
        for i, mhz in enumerate(FREQ):
            yield (key, OBS[key][1][:10], mhz, len(use), available[i], ok[i], control[i],
                   int(2*ok[i] > len(use)), int(2*control[i] > len(use)), strong[i], int(mhz == REF))


if __name__ == "__main__":
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow(("collection", "date", "mhz", "rows", "available", "matched", "shifted",
                  "detected", "control", "correlated", "reference"))
    out.writerows(visits())
