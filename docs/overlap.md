# What if a strong neighbour shares a frequency group?

A second grid can rescue a nearby signal. Choosing which reports to keep
from the two grids creates another opportunity to lose it. **Keep the
single-grid comparison in future tests.** None of the alternatives has
earned a default change to the experimental v8 client.

## F20 · Shift the groups by half their width

We replayed [v8 detections](fg.md) with four ways of filling the same
30 report slots. The original `spread` method groups frequencies in
10 Hz intervals and prioritises widely separated spikes. A second grid
moves these boundaries by 5 Hz. `overlap` alternates spikes from the two
ranked lists, starting with the primary. `detail` does the same after
excluding spikes from FFTs shorter than 8,192 samples on the second grid.
We added `merged` in F22 after seeing these three results.

Each method leaves the primary list's non-spike reports in their original
slots. We skip repeated input indices and then simulate the eight-spike
and eight-autocorrelation limits. Neither the selector nor the client
knows the injection parameters. The selector works on the completed
report stream. It cannot recover a signal absent from that stream.

Each number below counts **paired successes out of 15** after the limits.
We also moved the primary grid by 8.5 Hz and repeated the comparison on
the same reports. A row at the second origin is a sensitivity check on
the first, with no additional independent data.

| Initial separation and scene | Origin (Hz) | Spread | Overlap | Detail | Merged |
| --- | ---: | ---: | ---: | ---: | ---: |
| 8.25 Hz | 0 | 6 | 14 | 15 | 12 |
| 8.25 Hz | 8.5 | 0 | 14 | 15 | 14 |
| 18.25 Hz | 0 | 15 | 15 | 15 | 15 |
| 18.25 Hz | 8.5 | 15 | 15 | 15 | 15 |
| 18.25 Hz plus periodic carrier | 0 | 15 | 15 | 11 | 15 |
| 18.25 Hz plus periodic carrier | 8.5 | 15 | 15 | 11 | 15 |
| New 7.5–12 Hz plus periodic carrier | 0 | 12 | 12 | 5 | 15 |
| New 7.5–12 Hz plus periodic carrier | 8.5 | 13 | 9 | 6 | 13 |

Overlap fixed eight misses on the original close case. On the **new**
placements at origin zero, both methods had 12 successes, with one gain and one loss.
At the other origin it lost four and gained none. Detail led the old close
case and performed worst on the new placements. Pulse matches remained
13/15 in the periodic scenes, in both arms.

## F22 · Rerank the combined list

We formed the union of the two lists of spikes, starting with the primary
list. Keep the first primary spike. For each remaining slot choose the
spike farthest from its nearest already selected frequency. Resolve ties
by order in the union. The FG results above are exploratory for this rule.
We [specified a further check](continuation-protocol.md) in `878583b`
before scoring it. Each of the four [PG recordings](fields.md) received
three new placements. The 12 pairs reuse four backgrounds. All contained
the periodic carrier, recovered in both arms for every rule.

| Origin (Hz) | Rule | In the 30 | After type limits | Gained vs spread | Lost vs spread |
| ---: | --- | ---: | ---: | ---: | ---: |
| 0 | Spread | 7 | 7 | 0 | 0 |
| 0 | Overlap | 11 | 9 | 4 | 2 |
| 0 | Detail | 7 | 4 | 1 | 4 |
| 0 | Merged | 9 | 9 | 3 | 1 |
| 8.5 | Spread | 9 | 9 | 0 | 0 |
| 8.5 | Overlap | 11 | 10 | 2 | 1 |
| 8.5 | Detail | 9 | 6 | 0 | 3 |
| 8.5 | Merged | 10 | 9 | 1 | 1 |

The stage matters. At origin zero, two targets retained by overlap in
the 30 reports disappeared at the spike limit. Merged lost none at that
step but already had two fewer matches going in. Its perfect score on the
new FG placements at that origin did not carry over to PG.

## Controls and interpretation

For each run, we checked the regenerated workunit against the client
input. For all 75 reused FG runs the primary output at zero offset matched
the standalone spread client record for record. The 30 new FG and 24 new
PG runs used the same stock client with eight peaks per spectrum and a
short ±0.08 Hz/s drift range. We replayed the new rules offline. The
[design](continuation-protocol.md) fixes the placement ranges and seeds.
In new cases the target drifts towards a stronger stationary neighbour at
0.058 Hz/s. Both arms include two outer interferers and a half-second
periodic carrier.

A hit requires a spike or Gaussian report with FFT length at least 2,048
within one bin of the target at the report time. The corresponding one-bin
windows around the target and neighbour must be disjoint. A success
requires a hit only in the target-present arm. Across these tests no
target-absent arm matched, before or after the count limits. The two
windows can overlap late in the observation, so this rule can reject
real signals. Zero coincidences here gives no survey false-alarm rate.

We also measured how much of the 750–4,700 Hz range of starting frequencies
falls within one bin of any qualifying control report projected back at
the trial drift. This broader measure ignores the disjointness test.
Mean coverage at origin zero for spread, overlap, detail and merged was
0.510%, 0.546%, 0.378% and 0.513% for the new FG trials, and 0.613%,
0.622%, 0.404% and 0.591% for PG. Narrower bins alone can reduce coverage.

[FG scores](../results/overlap-scores.csv) · [PG scores](../results/grid-check.csv)
· [Gains and losses for all comparisons](../results/impact.csv).
`before` and `absent_before` count matching reports before the type limits.
`matches` and `absent` count those remaining. `positive_only` counts the
pair once. Reusing backgrounds and selecting crowded scenes preclude
a historical loss estimate.

## Reproduce

Complete [F14](fg.md#reproduce) first. Run each trial generator once in
a fresh output directory. Together they use about 670 MiB here.
Repeat the score commands alone to recheck existing trials.

```sh
g++ -std=c++11 -O2 -Wall -Wextra -Iclient tests/test_overlap.cpp -o out/test-overlap
out/test-overlap
g++ -std=c++11 -O2 -Wall -Wextra -Iclient client/replay-overlap.cpp -o out/replay-overlap
python3 -m experiments.overlap_trials
python3 -m experiments.overlap_scores > out/overlap-scores.csv
cmp out/overlap-scores.csv results/overlap-scores.csv
python3 -m experiments.grid_check
python3 -m experiments.overlap_scores --pg > out/grid-check.csv
cmp out/grid-check.csv results/grid-check.csv
python3 -m unittest tests.findings.test_f20_overlap tests.findings.test_f22_merged
```
