"""Compute recovery after a first visit lost to a temporary or persistent blocker."""

import csv
import sys
from collections import defaultdict
from pathlib import Path


def revisit(followups, blocked, persistence, duty, sensitivity):
    """Return probabilities of zero, one and at least two successful later visits.

    Start in the blocked state. Keep it with probability persistence, otherwise
    redraw from the blocked fraction. The same rule applies to a clear state.
    """
    if not isinstance(followups, int) or followups < 0 or not all(
            0 <= x <= 1 for x in (blocked, persistence, duty, sensitivity)):
        raise ValueError("Need a nonnegative visit count and probabilities")
    states = {(True, 0): 1.0}
    for _ in range(followups):
        updated = defaultdict(float)
        for (old, hits), weight in states.items():
            obstructed = persistence*old + (1-persistence)*blocked
            q = sensitivity*duty
            updated[True, hits] += weight*obstructed
            updated[False, hits] += weight*(1-obstructed)*(1-q)
            updated[False, min(2, hits+1)] += weight*(1-obstructed)*q
        states = updated
    return tuple(sum(w for (_, k), w in states.items() if k == i) for i in range(3))


def remove_blocker(rows):
    """Replay comparison on the same underlying samples, with one emitter removed."""
    key = {(r["source"], r["case"]): int(r["first30"]) > 0 for r in rows if r["mode"] == "one"}
    return {k: key[k, "target"] for k, c in key if c == "pair" and not key[k, c]}


if __name__ == "__main__":
    with Path("results/fields.csv").open() as f:
        print("Same background after removing the added steady tone:", remove_blocker(csv.DictReader(f)),
              file=sys.stderr)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("followups", "blocked", "persistence", "duty", "sensitivity",
                     "miss_all", "at_least_one", "at_least_two"))
    for n in (1, 2, 4, 12):
        for persistence in (0, 0.9, 1):
            for duty in (1, 0.1):
                params = (n, 0.2, persistence, duty, 0.8)
                p0, p1, p2 = revisit(*params)
                writer.writerow((*params, round(p0, 8), round(p1+p2, 8), round(p2, 8)))
