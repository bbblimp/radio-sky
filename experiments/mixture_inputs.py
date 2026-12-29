"""F58. Disjoint FG calibration and evaluation backgrounds at several strengths."""

from functools import lru_cache
from pathlib import Path

import numpy as np

from experiments.fg_trials import KEYS, sources
from experiments.refinement_scores import RESULTS, read
from experiments.transfer_inputs import Case, GAPS, RATIOS, SHAPES, main, placement

ROOT = Path("out/mixture")
TEST_RATIOS = (4, 8, 16, 32, 64)
SPANS = (2, 4)


@lru_cache(maxsize=1)
def training():
    meta = sorted(read(RESULTS/"fg-sources.csv"), key=lambda r: float(r["jd"]))
    if sorted(r["source"] for r in meta) != sorted(KEYS):
        raise ValueError("FG manifest changed")
    return frozenset(r["source"] for r in meta[:5])


def cases(key):
    train = key in training()
    if not train:
        yield Case(key, -1, 0, "none", "none", 0, None, None, None, None), None, None
    for j in range(8 if train else 4):
        f, strong, weak, a, b, direction = placement(np.random.default_rng([260580, KEYS.index(key), j]))
        def trial(ratio, shape, target, span):
            return Case(key, j, ratio, shape, target, span, f, weak, strong, direction), a, b
        if not train:
            yield trial(0, "none", "full", 16)
            for gate in GAPS:
                for n in SPANS:
                    yield trial(0, "none", gate, n)
        for ratio in RATIOS if train else TEST_RATIOS:
            for shape in SHAPES:
                yield trial(ratio, shape, "none", 0)
                if not train:
                    yield trial(ratio, shape, "full", 16)
                    if shape in GAPS:
                        for n in SPANS:
                            yield trial(ratio, shape, shape, n)


def expected():
    return [c for key in KEYS for c, _, _ in cases(key)]


if __name__ == "__main__":
    main(ROOT, expected, recordings=sources, schedule=cases, seed=58000)
