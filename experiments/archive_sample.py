"""Draw group ranks and analyse one paired, binary outcome per sampled group."""

import argparse
import csv
import math
from pathlib import Path
import random
import sys

# SETI@home: Data Analysis and Findings, Table 5. Ranks are NOT database IDs.
GROUPS = 7691384
BANDS = 256
SAMPLE = 20000
SEED = 20261229
COLUMNS = ("group_rank", "band_rank", "baseline", "alternative", "absent_base", "absent_alt")


def draw(population=GROUPS, n=SAMPLE, seed=SEED):
    """Simple random sampling without replacement. Both ranks start at one."""
    if not 0 < n <= population:
        raise ValueError("Invalid sample size")
    rng = random.Random(seed)
    ranks = sorted(rng.sample(range(1, population+1), n))
    return [(rank, rng.randrange(1, BANDS+1)) for rank in ranks]


def paired(rows, expected):
    """Reject missing, unpaired, substituted or duplicated observations."""
    remaining = set(expected)
    tally = dict(baseline_miss=0, alternative_miss=0, gained=0, lost=0,
                 both_miss=0, both_recover=0, false_base=0, false_alt=0)
    if not remaining or len(remaining) != len(expected):
        raise ValueError("Invalid draw")
    for row in rows:
        key = (int(row["group_rank"]), int(row["band_rank"]))
        if key not in remaining:
            raise ValueError(f"Unplanned or duplicate row {key}")
        remaining.remove(key)
        if any(row[k] not in ("0", "1") for k in COLUMNS[2:]):
            raise ValueError(f"Unobserved or non-binary outcome for {key}")
        a, b, fa, fb = (int(row[k]) for k in COLUMNS[2:])
        tally["baseline_miss"] += 1-a
        tally["alternative_miss"] += 1-b
        tally["gained"] += b*(1-a)
        tally["lost"] += a*(1-b)
        tally["both_miss"] += (1-a)*(1-b)
        tally["both_recover"] += a*b
        tally["false_base"] += fa
        tally["false_alt"] += fb
    if remaining:
        raise ValueError(f"Missing {len(remaining)} sampled groups")
    tally["net"] = tally["gained"] - tally["lost"]
    return tally


def bounds(total, n, signed=False, alpha=0.05):
    """Pointwise Hoeffding bound for binary outcomes or paired changes in [-1,1]."""
    low = -1 if signed else 0
    rate = total/n
    half = (1-low)*math.sqrt(math.log(2/alpha)/(2*n))
    return max(low, rate-half), min(1, rate+half)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--outcomes", type=Path, help="Completed draw for one pre-defined comparison")
    args = parser.parse_args()
    writer = csv.writer(sys.stdout, lineterminator="\n")
    draws = draw()
    if args.outcomes is None:
        writer.writerow(COLUMNS)
        for group, band in draws:
            writer.writerow((group, band, "", "", "", ""))
        return
    with args.outcomes.open() as source:
        tally = paired(csv.DictReader(source), draws)
    writer.writerow(("metric", "sample_sum", "n", "rate", "scenario_groups", "low95", "high95"))
    for name, total in tally.items():
        lo, hi = bounds(total, SAMPLE, name == "net")
        writer.writerow((name, total, SAMPLE, total/SAMPLE, round(total/SAMPLE*GROUPS),
                         math.floor(lo*GROUPS), math.ceil(hi*GROUPS)))


if __name__ == "__main__":
    main()
