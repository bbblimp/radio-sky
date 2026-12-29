# How much of an event fits in one workunit?

[Follow-up](seams.md) — the simulated boundary experiment now measures recovery and false alarms.

[Korpela et al., §III.2](https://arxiv.org/html/2506.14718v1) describe 107.37 s
workunits with about 20 s of overlap. That overlap was intentional. It protected
the roughly 13 s features the team expected. This calculation asks what changes
when we expand the search to longer events.

Assume continuous coverage in one subband, exactly 20 s overlap and a start time
uniformly distributed across the 87.37 s stride. Ignore the ends of an observation.

| Event length (s) | Fully contained | Worst coverage in best window |
| ---: | ---: | ---: |
| 13 | 100.0% | 100.0% |
| 20 | 100.0% | 100.0% |
| 30 | 88.6% | 83.3% |
| 60 | 54.2% | 66.7% |
| 90 | 19.9% | 61.1% |
| 120 | 0.0% | 58.3% |
| 240 | 0.0% | 44.7% |

For example, a 60 s event fits completely in a workunit for about 54% of
start times. In the worst alignment, one workunit gets the first 40 s and
the next gets the last 40 s. The middle 20 s appear twice. All 60 s are
present across the pair. A detector that needs only a short segment may
work perfectly well in either window.

## Derivation

Let W be window length, O overlap and D duration. The start phase since the
last window began lies in [0, W−O). A full event fits when that phase is at
most W−D. The resulting fraction is (W−D)/(W−O), clipped to [0, 1].

To maximise the captured duration, take the window whose centre is closest to
the event centre. At worst those centres are half a stride apart. The overlap
length then equals the smallest of D, W and (D+O)/2. Divide by D for the last
column. The tests check this against a sweep of explicit interval intersections.

## What would establish a detection loss?

Inject events with known total energy into a continuous stream before splitting.
Compare a single-window search with a search retaining state across windows,
counting duplicated samples once. Set thresholds independently on noise to
keep false alarms per observing hour equal. Score each original event once.
Report recovery versus start phase, duration and strength, including gaps,
interference and subband boundaries in later trials.

This calculation alone measures neither detection rates nor defects in any
version of the historical software.
