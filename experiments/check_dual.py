"""Compare all search decisions, peak bins and scores on identical F19 inputs."""

import csv
from itertools import product
import sys

import numpy as np

from experiments.dual_search import BLOCKS, CONDITIONS, PG, ROOT, decisions, evaluate, inputs, thresholds

FORMAT = np.dtype([("power", "<f4", 2), ("centres", "<i4", 2), ("flags", "<i4")])
CASES = set(product(PG, CONDITIONS))


def timings(label):
    with (ROOT/(label+".csv")).open() as stream:
        rows = list(csv.DictReader(stream))
    lookup = {(r["source"], r["case"]): r for r in rows}
    if set(lookup) != CASES or len(rows) != len(CASES):
        raise ValueError(f"Unexpected or duplicate inputs in {label}")
    return lookup


def compare(path, reference, cuts):
    results = np.fromfile(path, FORMAT)
    if (path.stat().st_size != BLOCKS*FORMAT.itemsize or not np.isfinite(results["power"]).all()
            or not np.array_equal(decisions(results["power"].astype(float), cuts), results["flags"])):
        raise ValueError(f"Malformed scores or inconsistent threshold flags in {path}")
    return (float(abs(reference["power"]-results["power"]).max()),
            int((reference["centres"] != results["centres"]).sum()),
            int((reference["flags"] != results["flags"]).sum()))


def study():
    cpu, native, gpu = map(timings, ("cpu", "native", "gpu"))
    cuts = np.loadtxt(ROOT/"cuts.txt")
    if not np.array_equal(thresholds(), cuts):
        raise ValueError("Calibration changed")
    for key in PG:
        for case, packed, _ in inputs(key):
            stem = ROOT/f"{key}-{case}"
            if packed.tobytes() != stem.with_suffix(".bin").read_bytes():
                raise ValueError(f"Input changed for {stem}")
            values = key, case
            with np.load(stem.with_suffix(".npz")) as r:
                for label, expected in zip(("power", "centres", "flags"), evaluate(packed, cuts)):
                    if not np.array_equal(r[label], expected):
                        raise ValueError(f"Reference {label} mismatch for {stem}")
                margin = np.min(abs(r["power"][:, [0, 0, 1]]-cuts))
                yield (*values, BLOCKS, margin, round(float(cpu[values]["cpu_ms"]), 6),
                       native[values]["one_ms"], native[values]["six_ms"], gpu[values]["gpu_ms"],
                       *compare(stem.with_suffix(".native"), r, cuts),
                       *compare(stem.with_suffix(".gpu"), r, cuts))


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "case", "blocks", "min_margin", "numpy_ms", "one_ms", "six_ms", "gpu_ms",
                     "native_max_error", "native_bin_changes", "native_flag_changes",
                     "gpu_max_error", "gpu_bin_changes", "gpu_flag_changes"))
    writer.writerows(study())
