"""F40. Inspect subband weights and repeat the edge test at the file's dispersion."""

import argparse
import csv
from pathlib import Path
import sys
import warnings

import numpy as np

from experiments.edge_distance import DM, METHODS, measure, observations

DISTANCES = (0, 4, 5, 8, 16)


def weights(rows):
    w = rows["DAT_WTS"][rows["TSUBINT"] >= 10].reshape(-1, 26, 128)
    if not w.size or not np.isfinite(w).all():
        raise ValueError("Missing channel weights")
    spread = np.ptp(w, axis=2)
    return spread.size, np.count_nonzero(spread), w.min(), w.max(), spread.max()


def metadata(file_id):
    from astropy.io import fits
    from astropy.utils.exceptions import AstropyUserWarning

    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="File may have been truncated.*",
                                category=AstropyUserWarning)
        with fits.open(Path("data/parkes-check")/(file_id+".prefix")) as f:
            dm = float(f["SUBINT"].header["DM"])
            history = f["HISTORY"].data
            # Decimal header text and binary table values differ at ~1e-13.
            if not np.allclose(history["DM"], dm, atol=1e-9, rtol=0):
                raise ValueError("Dispersion differs across history records")
            methods = ["|".join(sorted(set(history[k]))) for k in ("CAL_MTHD", "RFI_MTHD")]
            return dm, len(history), *methods


def compare(info, rows, dt, dm, earlier):
    groups = {}
    for result in measure(info, rows, dt, dm):
        file_id, _, _, band, side, d = result[:6]
        old = earlier[file_id, str(band), side, str(d)]
        for j, m in enumerate(METHODS):
            if d not in ((0, 1, 8) if m == "central" else DISTANCES):
                continue
            matched, shifted, correlated, detected = result[10+4*j:14+4*j]
            if int(old[m+"_correlated"]) != correlated:
                raise ValueError("Profile correlation changed with DM")
            groups.setdefault((side, d, m), []).append(
                (int(old[m+"_detected"]), detected, 2*shifted > int(old["rows"])))
    for key, pairs in groups.items():
        if len(pairs) != 21:
            raise ValueError("Incomplete subband sample")
        yield (*key, len(pairs), sum(a for a,b,c in pairs), sum(b for a,b,c in pairs),
               sum(b > a for a,b,c in pairs), sum(a > b for a,b,c in pairs), sum(c for a,b,c in pairs))


def study(mode):
    if mode == "dm":
        with Path("results/edge-distance.csv").open() as f:
            earlier = {(r["file"], r["band"], r["side"], r["steps_in"]): r for r in csv.DictReader(f)}
    for alternate in (False, True):
        for info, rows, dt in observations(alternate=alternate):
            dm, *history = metadata(info["file"])
            head = (int(alternate), info["file"], info["source"], info["utc"][:10], DM[info["source"]], dm)
            if mode == "weights":
                yield *head, *history, *weights(rows)
            else:
                for row in compare(info, rows, dt, dm, earlier):
                    yield *head, *row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("weights", "dm"))
    mode = parser.parse_args().mode
    out = csv.writer(sys.stdout, lineterminator="\n")
    fields = ("history_rows cal_mthd rfi_mthd groups nonuniform minimum maximum max_range"
              if mode == "weights" else "side steps_in method n original header gained lost shifted")
    out.writerow(("alternate", "file", "source", "date", "original_dm", "header_dm", *fields.split()))
    out.writerows(study(mode))
