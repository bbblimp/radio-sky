"""New reporting challenge on PG backgrounds for the merged-grid follow-up."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path

from experiments.dual_search import PG
from experiments.overlap_trials import inject, placement
from experiments.recordings import Recording, execute

ROOT = Path("out/grid-check")


def design(key, trial):
    index = PG.index(key)
    return placement(1700+500*trial, index+trial, [260220, index, trial])


def challenge(source, trial):
    return inject(source, 22000+PG.index(source.key), design(source.key, trial))


def generate(job):
    key, trial = job
    source = Recording.load(key)
    for case, data in challenge(source, trial):
        execute(ROOT/key/str(trial)/case, source.unit(data, peaks=8))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--jobs", type=int, default=4)
    with ThreadPoolExecutor(max_workers=parser.parse_args().jobs) as pool:
        list(pool.map(generate, product(PG, range(3))))
