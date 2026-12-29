"""Run the standalone reporting variants and check them against stock v8 output."""

import argparse
import csv
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from experiments.field_scores import analyse, group_priority, read
from experiments.field_trials import OFFSETS
from experiments.priority_check import BANDS, POSITIONS, design
from experiments.pulse_clock import CASES, OFFSET, SEEDS
from experiments.recordings import Recording, change
from experiments.replay import fields
from experiments.retention import diverse

LAB = Path("out/lab/radio-sky").resolve()


def inputs():
    for key in BANDS:
        for pos in POSITIONS:
            for case in ("target", "control", "target_only"):
                yield Path("priority8")/key/pos/case, key, design(key, pos)[1]
    for seed in SEEDS:
        for case in CASES:
            yield Path("pulse-clock")/str(seed)/case/"long", "data_channel", OFFSET
    for key in OFFSETS:
        if key.startswith("PG"):
            yield Path("fields")/key/"pair"/"four", key, OFFSETS[key]


def run(folder, unit, mode):
    folder.mkdir(parents=True, exist_ok=False)
    (folder/"work_unit.sah").write_bytes(unit)
    env = os.environ.copy()
    env.pop("RADIO_SKY_SPREAD", None)
    if mode == "spread":
        env["RADIO_SKY_SPREAD"] = "1"
    subprocess.run(["/usr/bin/time", "-o", "cost.csv", "-f", "%e,%U,%S,%M",
                    LAB, "-standalone", "-v", "0"], cwd=folder, check=True, timeout=240, env=env)
    print(folder, file=sys.stderr, flush=True)


def check(root, item, execute):
    path, key, hz = item
    original = Path("out")/path
    unit = change((original/"work_unit.sah").read_bytes(), b"max_signals", 30)
    if execute:
        for mode in ("grouped", "spread"):
            run(root/path/mode, unit, mode)
    source = Recording.load(key)
    rows, costs = read(original)
    frequencies = [float(fields(row)[b"detection_freq"]) for row in rows]
    selected = list(diverse(frequencies, width=10, base=source.base))
    indices = group_priority(selected, frequencies, source.base)
    expected = [rows[i-1] for i in indices]
    result = []
    for mode in ("stock", "grouped", "spread"):
        if mode == "stock":
            kept = rows[:30]
            examined = len(rows)
            exact = ""
        else:
            folder = root/path/mode
            if (folder/"work_unit.sah").read_bytes() != unit:
                raise ValueError(f"Unexpected input for {folder}")
            kept, costs = read(folder)
            trace = (folder/"stderr.txt").read_text()
            marker = re.search(r"Radio Sky examined (\d+) reports and kept (\d+)", trace)
            if not marker or int(marker[2]) != len(kept) or len(kept) != min(30, int(marker[1])):
                raise ValueError(f"Missing completion or inconsistent count in {folder}")
            examined = int(marker[1])
            exact = int(kept == expected) if mode == "grouped" else ""
        scored = analyse(source, kept, False, hz)
        result.append(dict(input=str(path), mode=mode, examined=examined, kept=len(kept),
                           matches=scored["matches"], after_filter=scored["filtered_first"],
                           exact_offline=exact, **costs))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--output", type=Path, default=Path("out/lab-checks"))
    args = parser.parse_args()
    writer = None
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        for group in pool.map(lambda x: check(args.output, x, args.run), inputs()):
            for row in group:
                if writer is None:
                    writer = csv.DictWriter(sys.stdout, fieldnames=row, lineterminator="\n")
                    writer.writeheader()
                writer.writerow(row)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
