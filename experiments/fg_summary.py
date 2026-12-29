"""Aggregate paired outcomes, rejecting missing backgrounds, controls and grids."""

import csv
from datetime import datetime
from itertools import product
from pathlib import Path
import sys

from experiments.fg_scores import MODES
from experiments.fg_trials import KEYS, CASES as CLIENT_CASES
from experiments.fg_modulation import METHODS
from experiments.modulation import CASES

RESULTS = Path("results")
PAIRS = (("close", "crowd", "close"), ("close", "crowd", "resolved_close"),
         ("near", "crowd", "near"),
         ("mixed", "pulse", "near"), ("pulse", "crowd", "clock"),
         ("mixed", "near", "clock"))


def load(name):
    with (RESULTS/(name+".csv")).open() as stream:
        return list(csv.DictReader(stream))


def index(rows, **dimensions):
    expected = set(product(*dimensions.values()))
    found = {}
    for r in rows:
        key = tuple(r[field] for field in dimensions)
        if key not in expected:
            raise ValueError(f"Unexpected or duplicate result {key}")
        expected.remove(key)
        found[key] = r
    if expected:
        raise ValueError(f"Missing {len(expected)} results")
    return found


def client_summary(rows):
    table = index(rows, source=KEYS, case=CLIENT_CASES, mode=MODES)
    for test, control, field in PAIRS:
        for mode in MODES:
            def hits(case, policy):
                return {k for k in KEYS if int(table[k, case, policy][field]) > 0}
            positives = hits(test, mode)
            absent = hits(control, mode)
            first = hits(test, "first") - hits(control, "first")
            distinct = positives - absent
            yield dict(case=test, metric=field, control=control, mode=mode, n=len(KEYS),
                       positive=len(positives), absent=len(absent), both=len(positives & absent),
                       positive_only=len(distinct), gain_vs_first=len(distinct-first),
                       loss_vs_first=len(first-distinct))


def modulation_summary(rows, manifest):
    index(manifest, source=KEYS)
    test = sorted(manifest, key=lambda r: float(r["jd"]))[5:]
    days = {r["source"]: datetime.strptime(r["time"], "%a %b %d %H:%M:%S %Y").date() for r in test}
    table = index(rows, source=days, case=("original", *CASES), method=METHODS)
    for case in ("original", *CASES):
        for method in METHODS:
            group = [table[k, case, method] for k in days]

            def total(column):
                return sum(int(r[column]) for r in group)

            if {int(r["trials"]) for r in group} != {4096}:
                raise ValueError("Unequal or incomplete evaluation streams")
            if len({r["threshold"] for r in group}) != 1:
                raise ValueError("Changed threshold across evaluation streams")
            summary = dict(case=case, method=method, n=total("trials"), alarms=total("alarms"),
                           gained_alarms=total("gained_alarms"), lost_alarms=total("lost_alarms"))
            if case != "original":
                def net(r):
                    return int(r["gained_centres"])-int(r["lost_centres"])
                leave_day_out = []
                for day in set(days.values()):
                    rest = [r for r in group if days[r["source"]] != day]
                    leave_day_out.append(100*sum(net(r) for r in rest)/sum(int(r["trials"]) for r in rest))
                summary.update({k: total(k) for k in ("centres", "gained_centres", "lost_centres",
                                                      "absent", "both")})
                summary.update(better_streams=sum(net(r) > 0 for r in group),
                               drop_date_low_pp=round(min(leave_day_out), 4),
                               drop_date_high_pp=round(max(leave_day_out), 4))
            yield summary


def write(rows):
    rows = list(rows)
    writer = csv.DictWriter(sys.stdout, list(rows[-1]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=["client", "modulation"])
    if parser.parse_args().study == "client":
        write(client_summary(load("fg-reports")))
    else:
        write(modulation_summary(load("fg-modulation"), load("fg-sources")))
