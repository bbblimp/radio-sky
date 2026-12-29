"""Score the synthetic workunit runs and test a frequency-diverse 30-record list."""

import argparse
import csv
from pathlib import Path
import sys

from experiments.inject import DRIFT, RATE
from experiments.replay import records, fields, compare

BASE = 1418916015.62
START_JD = 2451606.85836
CASES = ("target-30", "both-30", "both-300000", "interference-30",
         "interference-300000", "noise-30", "target-300000", "noise-300000")


def on_track(kind, values, target_hz=RATE/4):
    # The reference splitter maps a positive-frequency tone to decreasing
    # reported frequency. Compare at the record's own time, not the trial drift.
    elapsed = (float(values[b"time"]) - START_JD) * 86400
    expected = BASE + RATE - target_hz - DRIFT * elapsed
    length = int(values[b"fft_len"])
    return (kind in (b"spike", b"gaussian") and length >= 2048 and
            abs(float(values[b"detection_freq"]) - expected) < RATE / length)


def diverse(frequencies, capacity=30, width=100, base=BASE):
    """Keep the earliest report in each new frequency interval, up to capacity."""
    # Equivalent to a bounded buffer keeping first-per-cell and evicting
    # the latest duplicate whenever a new cell needs a slot.
    seen = set()
    extra = []
    for index, frequency in enumerate(frequencies, 1):
        cell = int((frequency - base) // width)
        if cell not in seen:
            seen.add(cell)
            yield index
            if len(seen) == capacity:
                return
        elif len(extra) < capacity:
            extra.append(index)
    yield from extra[:capacity - len(seen)]


def read_detections(path, target_hz=RATE/4):
    if (path.parent / "boinc_finish_called").read_text().strip() != "0":
        raise ValueError(f"Missing finish marker for {path}")
    raw = records(path.read_bytes())
    hits, frequencies, kinds = set(), [], []
    for index, record in enumerate(raw, 1):
        values = fields(record)
        frequencies.append(float(values[b"detection_freq"]))
        kinds.append(record[1:record.index(b">")])
        if on_track(kinds[-1], values, target_hz):
            hits.add(index)
    return hits, frequencies, kinds


def verify_pair(directory, case):
    short, long = [directory / f"{case}-{cap}" for cap in (30, 300000)]
    template = (short / "work_unit.sah").read_bytes()
    if template.count(b"<max_signals>30<") != 1 or template.replace(
            b"<max_signals>30<", b"<max_signals>300000<") != (long / "work_unit.sah").read_bytes():
        raise ValueError(f"Workunits differ beyond the cap for {short}")
    low, high = [records((p / "result.sah").read_bytes()) for p in (short, long)]
    if len(high) >= 300000 or len(low) != min(30, len(high)):
        raise ValueError(f"Unexpected record count for {short}")
    if low != high[:len(low)]:
        differences = compare(low, high[:len(low)])
        print(f"Prefix differs for {short}: {differences}", file=sys.stderr)


def score(path):
    hits, frequencies, _ = read_detections(path)
    kept = set(diverse(frequencies))
    narrow = set(diverse(frequencies, width=10))
    return len(frequencies), len(hits), min(hits, default=""), len(kept), len(kept & hits), len(narrow & hits)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path, help="One directory per seed")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("seed", "case", "records", "matches", "first_match", "retained", "hits_100hz", "hits_10hz"))
    for directory in args.runs:
        for condition in ("target", "both", "interference", "noise"):
            verify_pair(directory, condition)
        for case in CASES:
            writer.writerow((directory.name, case, *score(directory / case / "result.sah")))


if __name__ == "__main__":
    main()
