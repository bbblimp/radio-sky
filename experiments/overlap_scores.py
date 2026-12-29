"""Replay both grids without consulting the injected tracks during selection."""

import argparse
from concurrent.futures import ProcessPoolExecutor
import csv
from itertools import product
import subprocess
import sys

from experiments import grid_check
from experiments.recordings import Recording
from experiments.fg_scores import coverage, pulse_match, read
from experiments.fg_trials import boundary, OUTPUT, payloads, sources
from experiments.inject import DRIFT
from experiments.offsets import count_filter
from experiments.overlap_trials import OUTPUT as NEW, challenge, design
from experiments.replay import fields

MODES = ("spread", "overlap", "detail", "merged")
ORIGINS = (0, 8.5)
PAIRS = (("close", "crowd"), ("near", "crowd"), ("mixed", "pulse"), ("present", "absent"))


def select(source, records, include_full=False):
    lines = [str(source.base).encode()]
    kinds, values = [], []
    for r in records:
        k = r[1:r.index(b">")]
        v = fields(r)
        lines.append(b" ".join((b"1" if k == b"spike" else b"0", v[b"detection_freq"], v[b"fft_len"])))
        values.append(v)
        kinds.append(k)
    output = subprocess.check_output(["out/replay-overlap"], input=b"\n".join(lines)+b"\n")
    choices = {}
    if len(output.splitlines()) != len(ORIGINS)*len(MODES):
        raise ValueError("Recompile the selector for the new grid comparison")
    for key, line in zip(product(ORIGINS, MODES), output.splitlines()):
        ids = list(map(int, line.split()))
        if (len(ids) != min(30, len(records)) or len(ids) != len(set(ids))
                or any(i < 0 or i >= len(records) for i in ids)):
            raise ValueError("Invalid selection budget or indices")
        other = [(slot, i) for slot, i in enumerate(ids) if kinds[i] != b"spike"]
        if key[1] == "spread":
            preserved = other
        elif other != preserved:
            raise ValueError("Non-spike slots changed")
        if key == (0, "spread"):
            primary = [records[i] for i in ids]
        kept = [j-1 for j in count_filter((i+1 for i in ids), kinds)]
        choices[key] = ([(kinds[i], values[i]) for i in ids], [(kinds[i], values[i]) for i in kept])
    if include_full:
        full = list(zip(kinds, values))
        choices[0, "full"] = (full, full)
    return choices, primary


def score(source, events, neighbour, gap, side):
    ranges = []
    matches = clock = 0
    for kind, r in events:
        if kind == b"pulse" and pulse_match(source, r):
            clock += 1
        fft = int(r[b"fft_len"])
        if kind not in (b"spike", b"gaussian") or fft < 2048:
            continue
        drift = DRIFT * (float(r[b"time"])-source.jd)*86400
        half = source.rate/fft
        offset = float(r[b"detection_freq"])-source.base + side*drift
        ranges.append((offset-half, offset+half))
        if abs(gap-drift) > 2*half and abs(offset-(neighbour+side*gap)) < half:
            matches += 1
    return matches, clock, round(coverage(ranges), 9)


def replay(source):
    selected = {}
    for root, cases in ((OUTPUT, payloads(source)), (NEW, challenge(source))):
        for case, payload in cases:
            if case == "original":
                continue
            folder = root/source.key/case
            full = folder/"full" if root == OUTPUT else folder
            if (full/"work_unit.sah").read_bytes() != source.unit(payload, peaks=8):
                raise ValueError(f"Different input in {full}")
            selected[case], primary = select(source, read(full)[0])
            if root == OUTPUT and primary != read(folder/"spread")[0]:
                raise ValueError(f"Native comparison failed in {folder}")

    rows = []
    for case, control in PAIRS:
        if case == "present":
            target = design(source.key)
        else:
            target = boundary(source.key)-1, 8.25 if case == "close" else 18.25, 1, .06
        rows.extend(comparison(source, case, target, selected[case], selected[control]))
    return rows


def comparison(source, case, target, positive, control):
    neighbour, gap, side, amplitude = target
    for origin, method in product(ORIGINS, MODES):
        key = origin, method
        hits, clock, _ = score(source, positive[key][1], *target[:3])
        absent, blank_clock, area = score(source, control[key][1], *target[:3])
        before = score(source, positive[key][0], *target[:3])[0]
        blank_before = score(source, control[key][0], *target[:3])[0]
        yield (source.key, case, round(neighbour, 6), round(side*gap, 6), round(amplitude, 6),
               origin, method, hits, absent, int(hits > 0 and absent == 0), clock, blank_clock,
               area, before, blank_before)


def pg_check(key):
    source = Recording.load(key)
    rows = []
    for i in range(3):
        selected = {}
        for case, payload in grid_check.challenge(source, i):
            folder = grid_check.ROOT/key/str(i)/case
            if (folder/"work_unit.sah").read_bytes() != source.unit(payload, peaks=8):
                raise ValueError(f"Unexpected input in {folder}")
            selected[case], _ = select(source, read(folder)[0])
        rows.extend(comparison(source, f"pg{i}", grid_check.design(key, i),
                               selected["present"], selected["absent"]))
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pg", action="store_true")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("source", "case", "neighbour_hz", "signed_gap_hz", "amplitude",
                     "origin", "method", "matches", "absent", "positive_only",
                     "clock", "control_clock", "control_coverage", "before", "absent_before"))
    with ProcessPoolExecutor(max_workers=4) as pool:
        jobs = pool.map(pg_check, grid_check.PG) if args.pg else pool.map(replay, sources())
        for group in jobs:
            writer.writerows(group)
