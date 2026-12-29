"""Score fixed targets and paired controls using the original v8 report order."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import csv
from pathlib import Path
import re
import subprocess
import sys

from experiments.fg_trials import (OUTPUT, PERIOD, PULSE_HZ, boundary, payloads, sources, symbols)
from experiments.field_scores import coverage, interval, read
from experiments.inject import DRIFT, N
from experiments.offsets import count_filter
from experiments.recordings import tag
from experiments.replay import fields

SELECTOR = Path("out/replay-retention")
MODES = ("full", "first", "grouped", "spread", "shift8.5", "shift50")


def selected(base, kinds, freq):
    """Replay the C++ buffer against the decimal frequencies as printed."""
    data = [str(base).encode()]
    for kind, hz in zip(kinds, freq):
        data.append((b"1 " if kind == b"spike" else b"0 ") + hz)
    choices = subprocess.check_output([SELECTOR], input=b"\n".join(data)+b"\n").splitlines()
    if len(choices) != 4:
        raise ValueError("Missing selector output")
    first = list(range(min(len(kinds), 30)))
    result = dict(full=range(len(kinds)), first=first)
    for mode, line in zip(MODES[2:], choices):
        indices = list(map(int, line.split()))
        if (len(indices) != len(first) or len(indices) != len(set(indices))
                or any(i < 0 or i >= len(kinds) for i in indices)):
            raise ValueError(f"Bad indices for {mode}")
        result[mode] = indices
    return result


def pulse_match(source, row, period=PERIOD, hz=PULSE_HZ):
    return (abs(float(row[b"period"])/period-1) <= 0.01
            and abs(float(row[b"detection_freq"])-source.base-hz)
            < source.rate/int(row[b"fft_len"]))


def resolved_close(source, row):
    """Post hoc diagnostic. Require disjoint ±one-bin windows at report time."""
    elapsed = (float(row[b"time"])-source.jd)*86400
    separation = abs(8.25-DRIFT*elapsed)
    return separation > 2*source.rate/int(row[b"fft_len"])


def score(source, case, full, native):
    kinds, hz, regions, clock = [], [], {}, set()
    for i, report in enumerate(full):
        row = fields(report)
        kind = report[1:report.index(b">")]
        kinds.append(kind)
        hz.append(row[b"detection_freq"])
        span = interval(source, kind, row, False)
        if span:
            regions[i] = span
        if kind == b"pulse" and pulse_match(source, row):
            clock.add(i)

    edge = boundary(source.key)
    matches = [{i for i, (a, b) in regions.items() if a < edge+step < b}
               for step in (7.25, 17.25)]
    resolved = {i for i in matches[0] if resolved_close(source, fields(full[i]))}
    lists = selected(source.base, kinds, hz)
    if [full[i] for i in lists["spread"]] != native:
        raise ValueError(f"Native selector mismatch for {source.key}/{case}")

    for mode, before in lists.items():
        keep = (before if mode == "full" else
                [j-1 for j in count_filter((i+1 for i in before), kinds)])
        count = Counter(kinds[i] for i in keep)
        yield dict(source=source.key, case=case, mode=mode, reports=len(keep),
                   spikes=count[b"spike"], pulses=count[b"pulse"],
                   clock=len(clock.intersection(keep)),
                   close_pre=len(matches[0].intersection(before)),
                   near_pre=len(matches[1].intersection(before)),
                   close=len(matches[0].intersection(keep)), near=len(matches[1].intersection(keep)),
                   resolved_close=len(resolved.intersection(keep)),
                   coverage=round(coverage(regions[i] for i in keep if i in regions), 9))


def checked(source, case, payload, folder):
    full, _ = read(folder/"full")
    native, _ = read(folder/"spread")
    for mode, unit in (("full", source.unit(payload, peaks=8)),
                       ("spread", source.unit(payload, cap=30, peaks=8))):
        if (folder/mode/"work_unit.sah").read_bytes() != unit:
            raise ValueError(f"Unexpected input in {folder}/{mode}")
    marker = f"Radio Sky examined {len(full)} reports and kept {len(native)}."
    if marker not in (folder/"spread"/"stderr.txt").read_text():
        raise ValueError(f"Native and stock totals differ in {folder}")
    yield from score(source, case, full, native)


def manifest(source):
    head = source.header
    return dict(source=source.key, name=re.search(rb"<name>([^<]+)", head)[1].decode(),
                time=tag(head, b"time_recorded").decode(), jd=source.jd,
                seconds=N/source.rate, base_hz=source.base, boundary_hz=boundary(source.key),
                angle_deg=tag(head, b"true_angle_range").decode(), symbols_sha256=symbols(source.payload))


def score_source(source, root):
    rows = []
    for case, payload in payloads(source):
        rows.extend(checked(source, case, payload, root/source.key/case))
    return rows


def table(root, metadata, jobs):
    inputs = sources()
    if metadata:
        yield from map(manifest, inputs)
    else:
        with ProcessPoolExecutor(max_workers=jobs) as pool:
            for group in pool.map(score_source, inputs, [root]*len(inputs)):
                yield from group


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--manifest", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    for i, row in enumerate(table(args.output, args.manifest, args.jobs)):
        if i == 0:
            writer = csv.DictWriter(sys.stdout, row.keys(), lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)
