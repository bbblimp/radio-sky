"""Score a fixed signal track and quantify confusion with other possible frequencies."""

import argparse
import csv
from pathlib import Path
import sys

from experiments.field_trials import CASES, MODES, OFFSETS, OUTPUT
from experiments.inject import DRIFT, N
from experiments.offsets import count_filter
from experiments.recordings import HASHES, LIMIT, Recording
from experiments.replay import fields, records
from experiments.retention import diverse


def coverage(intervals, lo=750, hi=4700):
    """Fraction of a continuous starting-frequency range covered at least once."""
    end, total = lo, 0.0
    for a, b in sorted(intervals):
        a = max(a, end)
        b = min(b, hi)
        if b > a:
            total += b-a
            end = b
    return total/(hi-lo)


def interval(source, kind, row, burst):
    """Starting offsets that meet the one-bin match at this record's time."""
    length = int(row[b"fft_len"])
    if kind not in (b"spike", b"gaussian") or length < 2048:
        return None
    elapsed = (float(row[b"time"]) - source.jd)*86400
    if burst and not 3/8 <= elapsed*source.rate/N < 5/8:
        return None
    centre = float(row[b"detection_freq"])-source.base + DRIFT*elapsed
    return centre - source.rate/length, centre + source.rate/length


def group_priority(selected, frequencies, base):
    """Reorder the same reports, first using one per 100 Hz interval."""
    if not selected:
        return []
    order = diverse([frequencies[i-1] for i in selected], capacity=len(selected),
                    width=100, base=base)
    return [selected[i-1] for i in order]


def analyse(source, rows, burst, offset=None):
    kinds, frequencies, regions = [], [], {}
    for i, record in enumerate(rows, 1):
        kind = record[1:record.index(b">")]
        row = fields(record)
        kinds.append(kind)
        frequencies.append(float(row[b"detection_freq"]))
        span = interval(source, kind, row, burst)
        if span is not None:
            regions[i] = span
    if offset is None:
        offset = OFFSETS[source.key]
    hits = {i for i, (a, b) in regions.items() if a < offset < b}
    first = list(range(1, min(30, len(rows))+1))
    selected = list(diverse(frequencies, width=10, base=source.base))
    if len(selected) != len(first):
        raise ValueError("Unequal retention budgets")
    original = list(count_filter(first, kinds))
    chrono = list(count_filter(sorted(selected), kinds))
    priority = list(count_filter(selected, kinds))
    grouped = list(count_filter(group_priority(selected, frequencies, source.base), kinds))
    scores = {name: len(hits.intersection(indexes)) for name, indexes in (
        ("first30", first), ("diverse10", selected), ("filtered_first", original),
        ("filtered_chrono", chrono), ("filtered_priority", priority),
        ("filtered_grouped", grouped))}
    def occupancy(indices):
        return round(coverage(regions[i] for i in indices if i in regions), 8)

    return dict(records=len(rows), matches=len(hits), first_match=min(hits, default=""),
                **scores, covered_full=round(coverage(regions.values()), 8),
                covered_first=occupancy(first), covered_diverse=occupancy(selected),
                covered_filtered_first=occupancy(original), covered_filtered_grouped=occupancy(grouped))


def read(folder):
    if (folder/"boinc_finish_called").read_text().strip() != "0":
        raise ValueError(f"Incomplete run in {folder}")
    result = folder/"result.sah"
    rows = records(result.read_bytes())
    if len(rows) >= LIMIT:
        raise ValueError(f"Reached search cap in {folder}")
    wall, user, system, memory = (folder/"cost.csv").read_text().strip().split(",")
    return rows, dict(wall_s=wall, cpu_s=f"{float(user)+float(system):.2f}",
                      peak_kib=int(memory), result_bytes=result.stat().st_size)


def check_inputs(source, folder, case, mode):
    cap, peaks = MODES[mode]
    template = (folder.parent/"one"/"work_unit.sah").read_bytes()
    data = template.split(b"<data length=")[1].split(b">", 1)[1].split(b"</data>")[0]
    if case == "original" and data != source.explicit_payload():
        raise ValueError(f"Unexpected change to control in {folder}")
    if source.unit(data, cap, peaks) != (folder/"work_unit.sah").read_bytes():
        raise ValueError(f"Input mismatch in {folder}")


def table(output):
    for key in HASHES:
        source = Recording.load(key)
        for case in CASES:
            for mode in ("one", "four", "stop"):
                if mode == "stop" and case != "pair":
                    continue
                folder = output/key/case/mode
                check_inputs(source, folder, case, mode)
                rows, costs = read(folder)
                if mode == "one":
                    prefix = rows[:30]
                if mode == "stop" and rows != prefix:
                    print(f"Numerical or ordering difference for {folder}", file=sys.stderr)
                yield dict(source=key, case=case, mode=mode,
                           **analyse(source, rows, case == "burst"), **costs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    for i, row in enumerate(table(args.output)):
        if i == 0:
            writer = csv.DictWriter(sys.stdout, fieldnames=row.keys(), lineterminator="\n")
            writer.writeheader()
        writer.writerow(row)


if __name__ == "__main__":
    main()
