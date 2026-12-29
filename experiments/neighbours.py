"""F36. Pair an added drifting neighbour with weak targets at three separations."""

import csv
import numpy as np

from experiments.drift_search import FFT, N, SAMPLE_RATE, signs, time_axis, tone
from experiments.fg_trials import KEYS, sources
from experiments.refinement_inputs import ROOT
from experiments.refinement_scores import RESULTS, limits, read

GAPS = (80, 160, 800)
FIRST = 562


def fixtures():
    t = time_axis(N, SAMPLE_RATE)
    for s in sources():
        i = KEYS.index(s.key)
        x = s.restore(36000+i)/np.sqrt(2)
        for j in range(4):
            rng = np.random.default_rng([260360, i, j])
            centre = rng.uniform(8000, 24000)
            bright, weak = rng.uniform(-.16, .16, 2)
            a, b = rng.uniform(0, 2*np.pi, 2)
            direction = rng.choice([-1, 1])
            y = x + tone(t, centre*SAMPLE_RATE/FFT, bright)*np.exp(1j*a)*np.sqrt(256/N)
            yield s.key, "bright", j, signs(y), centre, bright
            for gap in GAPS:
                target = centre+direction*gap
                z = tone(t, target*SAMPLE_RATE/FFT, weak)*np.exp(1j*b)*np.sqrt(128/N)
                yield s.key, str(gap), j, signs(y+z), target, weak


def threshold():
    return limits([r for r in read(RESULTS/"drift-noise.csv") if r["sample"] == "train"])["fine"]


if __name__ == "__main__":
    with (ROOT/"neighbours.csv").open("w") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("id", "source", "case", "placement", "centre", "rate"))
        for idx, (key, case, j, packed, centre, rate) in enumerate(fixtures(), FIRST):
            packed.tofile(ROOT/f"{idx}.bin")
            out.writerow((idx, key, case, j, centre, rate))
    (ROOT/"cut.txt").write_text(str(threshold())+"\n")
