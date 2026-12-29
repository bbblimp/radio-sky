"""Compare native-channel dispersion with two explicit classroom axis hypotheses."""

import argparse
import csv
import sys
from datetime import datetime

import numpy as np

from experiments.dispersion import classroom, fit
from experiments.p595 import OBS, read_rows, measure
from experiments.vela import delays


def compare(collection, download=False):
    stamp = datetime.fromisoformat(OBS[collection][1])
    name = stamp.strftime("uwl_%y%m%d_%H%M%S_b2.rf")
    profiles, displayed, chart_dt = classroom(name, download)
    rows, dt, total = read_rows(collection, download)
    # UWL has a 128 MHz subband from 1344 to 1472 MHz. Test the hypothesis
    # that the classroom channels are contiguous equal groups in this band.
    freq = rows[0]["DAT_FREQ"]
    band = freq[(freq >= 1344) & (freq < 1472)]
    candidate = band.reshape(8, 16).mean(axis=1)
    if not np.array_equal(candidate, displayed + 4):
        raise ValueError("Unexpected frequency grid")
    selected = [r for r in rows if r["TSUBINT"] >= 10]
    native = np.array([measure(r, dt)[0] for r in selected])
    lag, _ = delays(profiles)
    chart = fit(lag, displayed, chart_dt)[0]
    timing = fit(lag, displayed, dt)[0]
    joint = fit(lag, candidate, dt)[0]
    return (stamp.date(), collection, len(selected), total, f"{dt*1024000:.5f}",
            *(f"{x:.4f}" for x in (chart, timing, joint, native.mean(),
                                  native.std(ddof=1), joint-native.mean())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("date", "collection", "used_rows", "available_rows", "period_ms",
                     "chart_dm", "timing_only_dm", "candidate_dm", "native_dm",
                     "native_row_sd", "candidate_minus_native"))
    for collection in OBS:
        writer.writerow(compare(collection, args.download))


if __name__ == "__main__":
    main()
