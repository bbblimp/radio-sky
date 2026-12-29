"""Inspect both masks at the same correctly localised F47 or F49 burst peak."""

from collections import Counter
from itertools import product

import numpy as np

from experiments.interruption_analysis import matches
from experiments.refinement_scores import RESULTS, emit, read
from experiments.shared_slot import study
from experiments.track_reference import SEGMENTS, keep

GATES = {"centre": slice(6, 10), "start": slice(4)}


def retained(row, level):
    """Which active segments contribute power at the reach12 winner?"""
    active = int(row[f"active{level}"])
    local = np.array([int(row[f"far{i}"]) if active & (1 << i) else np.nan
                      for i in range(SEGMENTS)])
    delta = int(row["reach12_bin"]) - int(row["primary_bin"])
    residual = float(row["primary_rate"]) - float(row["reach12_rate"])
    return keep(np.array([delta]), residual, f"reach{level}", local=local)[GATES[row["target"]], 0]


def audit():
    cuts, data = study()
    for split, stem in (("PG", "reach"), ("FG", "reserve")):
        rows = read(RESULTS / (stem + "-scores.csv"))
        for gate in GATES:
            before, after = (data[split, gate, gate, m][1] for m in ("reach12", "reach8"))
            counts = Counter()
            for r in rows:
                key = r["source"], int(r["placement"])
                if (r["split"] != "test" or r["neighbour"] != gate or
                        r["target"] != gate or key not in before):
                    continue
                if not matches(r, r, "reach12", cuts["reach12"][1], 0.):
                    raise ValueError("Expected a correct secondary peak")
                high, low = retained(r, 12), retained(r, 8)
                if (low & ~high).any():
                    raise ValueError("Masks are not nested for this burst")
                counts[key in after, int((high & ~low).sum())] += 1
            if sum(counts.values()) != len(before):
                raise ValueError("Unmatched burst placement")
            for kept, removed in product((True, False), range(5)):
                yield split, gate, "kept" if kept else "lost", removed, counts[kept, removed]


if __name__ == "__main__":
    emit(("split", "gap", "reach8_outcome", "additional_segments_masked", "n"), audit())
