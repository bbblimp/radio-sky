"""Find which native channel groups share off-pulse structure with the classroom series."""

from datetime import datetime
from pathlib import Path
import csv
import sys

import numpy as np

from experiments.p595 import OBS, read_rows
from experiments.vela import observation


def offpulse(profiles, halfwidth=128):
    """Align maxima and omit a quarter rotation centred on the pulse."""
    aligned = np.array([np.roll(p, 512-p.argmax()) for p in profiles])
    aligned -= np.median(aligned, axis=1, keepdims=True)
    aligned[:, 512-halfwidth:512+halfwidth] = 0
    norms = np.linalg.norm(aligned, axis=1, keepdims=True)
    if not np.all(np.isfinite(norms) & (norms > 0)):
        raise ValueError("Invalid off-pulse profile")
    return np.fft.rfft(aligned / norms)


def similarity(teaching, native):
    """Largest normalized circular correlation within six bins of peak alignment."""
    cross = np.fft.irfft(teaching[:, None, :] * native[None, :, :].conj())
    return cross[:, :, np.arange(-6, 7)].max(axis=-1)


def scan(matrix):
    """Mean agreement within eight consecutive groups of 16 one-MHz channels."""
    if matrix.shape != (8, 164):
        raise ValueError("Expected 8 x 164 comparisons")
    selected = np.arange(128) // 16
    return np.array([matrix[selected, np.arange(128) + i].mean() for i in range(37)])


def profiles(collection):
    stamp = datetime.fromisoformat(OBS[collection][1])
    name = stamp.strftime("uwl_%y%m%d_%H%M%S_b2.rf")
    classroom = observation(name, False)
    rows, _, _ = read_rows(collection, False)
    # Use all four downloaded rows, including short partial rows. Different
    # from the per-row DM fit, here we want all available shared samples.
    block = slice(620, 784)
    if not np.all(rows["DAT_FREQ"][:, block] == np.arange(1324.5, 1488)):
        raise ValueError("Unexpected native channels")
    def field(key):
        return rows[key].reshape(4, 4, -1, 1)[:, :2, block]
    power = rows["DATA"][:, :2, block].astype(float)*field("DAT_SCL") + field("DAT_OFFS")
    return classroom, np.average(power.sum(axis=1), axis=0, weights=rows["TSUBINT"])


def main():
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("classroom", "archive", "mask_bins", "best_edge_mhz",
                     "best_score", "edge1340_score", "edge1344_score"))
    pairs = {key: profiles(key) for key in OBS}
    controls = {}
    for halfwidth in (128, 192):
        transformed = {key: (offpulse(a, halfwidth), offpulse(b, halfwidth))
                       for key, (a, b) in pairs.items()}
        for i, (a, _) in transformed.items():
            for j, (_, b) in transformed.items():
                matrix = similarity(a, b)
                controls[2*halfwidth, i, j] = matrix
                scores = scan(matrix)
                writer.writerow((i, j, 2*halfwidth, 1324+scores.argmax(),
                                 *(f"{v:.5f}" for v in [scores.max(), scores[16], scores[20]])))
    with Path("results/map-excess.csv").open("w") as target:
        excess = csv.writer(target, lineterminator="\n")
        excess.writerow(("archive", "mask_bins", "best_edge_mhz", "edge1340_excess",
                         "edge1344_excess", "next_best_edge_mhz", "next_best_excess"))
        for mask in (256, 384):
            for j in OBS:
                diff = controls[mask, j, j] - np.mean(
                    [controls[mask, i, j] for i in OBS if i != j], axis=0)
                scores = scan(diff)
                best, second = np.argsort(scores)[-2:][::-1]
                excess.writerow((j, mask, 1324+best, f"{scores[16]:.5f}", f"{scores[20]:.5f}",
                                 1324+second, f"{scores[second]:.5f}"))
                if j == 79748 and mask == 256:
                    np.savetxt(Path("results/december-map.csv"), diff, fmt="%.5f", delimiter=",")


if __name__ == "__main__":
    main()
