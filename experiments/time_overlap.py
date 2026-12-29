"""Time containment for an event starting uniformly within a workunit stride."""

from dataclasses import dataclass
from math import isfinite

# Approximate parameters from Korpela et al. (2025), section III.
WINDOW = 107.37
OVERLAP = 20.0


@dataclass(frozen=True)
class Coverage:
    full: float
    worst_best: float


def coverage(duration, window=WINDOW, overlap=OVERLAP):
    """Return full-containment probability and worst best-window time fraction.

    Assume a continuous train of windows with no observation edges or gaps.
    Units must agree. Neither quantity measures detection probability.
    """
    if not all(map(isfinite, (duration, window, overlap))):
        raise ValueError("Inputs must be finite")
    if duration <= 0 or not 0 <= overlap < window:
        raise ValueError("Require duration > 0 and 0 <= overlap < window")

    stride = window - overlap
    # The most recent window has between overlap and window seconds left.
    full = min(1.0, max(0.0, (window - duration) / stride))
    # At worst the event centre lies halfway between window centres.
    captured = min(duration, window, (duration + overlap) / 2)
    return Coverage(full, captured / duration)


def report():
    print("| Event length (s) | Fully contained | Worst coverage in best window |")
    print("| ---: | ---: | ---: |")
    for duration in (13, 20, 30, 60, 90, 120, 240):
        result = coverage(duration)
        print(f"| {duration} | {result.full:.1%} | {result.worst_best:.1%} |")


if __name__ == "__main__":
    report()
