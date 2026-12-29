# What happens when the bright signal disappears?

**A search that follows a bright signal can start removing the weak
one during a gap.** On ten Arecibo benchmark recordings we tried two
ways of deciding which parts of the spectrum to ignore. A rule that
lets them share one extra report recovered eight more central bursts
than the more aggressive filter alone. The gentler filter still won
on bursts. The choice depends on what we want to keep.

These are controlled injections in a standalone GPU search. They
measure which signals we could locate at one Fourier resolution.
The historical SETI@home client remains unchanged.

## F49 · Can two filters share one report?

We kept the first detection. To look for a second signal we excluded
a narrow band around the strongest nearby peak in each of 16 time
segments. Filter 8 excludes peaks above 8 units of segment power.
Filter 12 leaves more of the spectrum available by requiring power
above 12. Each searches within 96 bins to either side of the first
detection. The number in the filter name is distinct from the final
threshold for issuing a report.

Each rule issued 14 extra reports on the same 280 calibration inputs
containing only the bright injection. The shared rule first allowed
seven reports from filter 8. Where it declined to report, filter 12
could issue seven more across the remaining 273 inputs. The resulting
strict score thresholds were 49.560 and 78.486 respectively, versus
49.017 and 63.471 when each ran alone. We kept those thresholds fixed.
The search can return at most two reports in total. Computing both
alternatives costs extra work.

### Ten later FG recordings with new placements

| Outcome | Filter 8 | Filter 12 | Shared |
| --- | ---: | ---: | ---: |
| Continuous weak signal recovered out of 280 | 99 | 77 | **100** |
| Burst during central gap out of 40 | 20 | **30** | 28 |
| Burst during initial gap out of 40 | 15 | **26** | 19 |
| Initial burst scored at its active time out of 40 | 25 | **37** | 32 |
| Extra reports on 280 bright-only controls | 27 | **14** | 24 |

With four placements per recording, the central burst improvement
over filter 8 appeared on seven recordings and tied on three. Eight
placements improved and none regressed. Relative to filter 12 the
shared rule gained four central bursts and lost six. For continuous
signals it retained all 99 of filter 8's matches and all 77 of filter
12's. The extra reports on controls varied despite equal calibration
budgets. They measure review effort. Backgrounds may contain other
signals.

### Four PG recordings replayed after seeing F47

| Outcome | Filter 8 | Filter 12 | Shared |
| --- | ---: | ---: | ---: |
| Continuous weak signal recovered out of 448 | 198 | 167 | 198 |
| Burst during central gap out of 64 | 21 | 53 | 44 |
| Burst during initial gap out of 64 | 14 | 39 | 33 |
| Extra reports on 448 bright-only controls | 6 | 21 | 13 |

This replay helped design the comparison, so the FG results above are
the stronger check. In both groups the placements are new to the
specified experiment, while the underlying recordings have appeared
in earlier studies. The [shared rule](../experiments/shared_slot.py)
reuses F47 calibration and noise scores. Of 4,096 synthetic noise
checks the primary triggered 51 times. There were five further reports
for filter 8, zero for filter 12 and four for the shared rule.

[New FG scores](../results/reserve-scores.csv) · [Decisions by condition](../results/shared-slot.csv)
· [Paired gains and losses](../results/impact.csv)

### Which part of a burst was removed?

After scoring we took each correct filter 12 localisation and inspected
both masks at that same frequency and drift. A burst spans four
segments. Of the 30 correct central bursts on FG, filter 8 lost 14.
It removed one additional burst segment in one loss, two in eight
losses and three in five losses. Of the 16 retained matches, nine also
lost some contributing segments. On PG all 33 losses likewise involved
extra masking. This is consistent with suppressing the very signal we
seek. The winning peak and final score cut can change too, so segment
loss alone cannot explain every decision.

[Mask audit including initial gaps](../results/burst-masks.csv) · [Calculation](../experiments/burst_masks.py)

## Experimental setup

We [restored magnitudes](drift.md) to archived Arecibo sign pairs,
added tones, and quantised back to signs. One 107.37 s workunit
provides 16 consecutive 65,536-point transforms. Both tones have the
same nominal frequency at the midpoint and drift in opposite
directions. The neighbour has 16 times the weak signal's energy
(2,048 versus 128) before quantisation. Total energy stays fixed,
so gaps increase power while the transmitter is active.

We used seven neighbours per placement. They followed a straight
line, a quadratic, that quadratic with a central or initial gap, a
quadratic with a deep fade, a sharp change of slope or a sinusoidal
frequency excursion. We retained the original, weak-only, bright-only
and paired inputs. The [protocol](interruptions-protocol.md) gives
equations, random seeds and calibration budgets. The first five
[FG recordings](fg.md) by date supplied calibration placements.
Each experimental stage drew fresh placements.

The [two-stage search](refined-search.md) always keeps its first
report above 51.3457756 and only then looks for another. A positive
requires a report within half a bin of the weak carrier at the midpoint
and within 0.01 Hz/s of its drift, with no such report in the paired
control lacking that carrier. An early burst also gets a separate
check at its own centre. The search never receives the burst times.

## F43 and F44 · The first attempt failed when we limited reports

For each of ten later FG recordings we used eight placements, each
with seven neighbour shapes. The straight and quadratic masks follow
the [earlier search](tracking.md). The quadratic fit needs at least
eight usable segments including both outer quarters. Otherwise the
search falls back to a straight line. With a gap at the start, all
80 bright-only controls fell back and all 80 produced extra reports
at the original threshold.

The segment methods locate peaks independently within 32 bins of
the first line. They require power above 12, account for motion during
each segment and add a margin of three or five bins. Segments without
a qualifying peak retain all their data. With fewer than four
qualifying segments the method falls back to the straight mask.

| Method | Weak hits at original cut | Extra reports at original cut | Weak hits at frozen cut | Extra reports at frozen cut |
| --- | ---: | ---: | ---: | ---: |
| Straight | 25 | 483 | 0 | 40 |
| Quadratic | 129 | 200 | 0 | 43 |
| Segment, three bins | 119 | 233 | 0 | 23 |
| Segment, five bins | 123 | 226 | 0 | 23 |

Each column has 560 trials. At the original cut both reports used the
same threshold. For the frozen comparison each method received its
own second threshold allowing 14 extras on 280 mixed calibration
controls. Residual bright peaks drove those thresholds so high that
every weak signal was missed. Even setting cuts retrospectively at 28
extras on the 560 evaluation controls gave zero recoveries. Setting a
separate cut for each known neighbour shape at four extras per 80
gave 25, 109, 112 and 112 hits respectively. That diagnostic requires
information unavailable in a blind search.

## F45 · Does a gap help a burst?

At the original cut, moving the gap onto the central burst raised
five-bin recovery from 16 to 77 of 80, gaining 63 and losing two.
The burst alone scored 78. For the initial burst, both schedules
scored 53, exchanging four gains and four losses. Evaluating frequency
at the centre of that burst instead of extrapolating to the workunit
midpoint gave 77 with overlap and 78 in the gap. The initial burst
alone went from 51 to 78 under that change of reference time.
Neither gap yielded any burst hits under the frozen mixed thresholds.

[Individual scores](../results/interruption-scores.csv) · [Calibration and outcomes](../results/interruption-summary.csv)

## F47 · Measure farther away while keeping the same narrow exclusion

We extended the peak measurement radius from 32 to 96 bins, keeping
the five-bin margin. The earlier window could miss portions of the
moving neighbour. We recalibrated on five FG backgrounds and evaluated
16 placements on each of four PG backgrounds. With one threshold per
method fixed at 14 extras on 280 calibration controls we obtained the
following results.

| Method | Weak hits out of 448 | Extra reports on 448 controls | Central burst in gap out of 64 |
| --- | ---: | ---: | ---: |
| Straight | 0 | 22 | 0 |
| Quadratic | 0 | 34 | 0 |
| Segment, 32 bins, power above 12 | 0 | 18 | 0 |
| Filter 12, 96 bins | 167 | 21 | 53 |
| Filter 8, 96 bins | 198 | 6 | 21 |

Filter 8 recovered 39, 62, 47 and 50 continuous targets out of 112
per recording. At a retrospective 22 extra reports each, the last two
methods recovered 169 and 198 while the first three still recovered
none. Lowering the segment threshold from 12 to 8 at frozen report
cuts gained one aligned central burst and lost 33. That tradeoff
motivated F49.

[PG and calibration scores](../results/reach-scores.csv) · [All thresholds and counts](../results/reach-summary.csv)

## Limits and reproduction

The repeated shapes share placement, noise and signs. Forty FG burst
trials use ten recordings. The selected FG and PG benchmarks cannot
tell us how often these conditions occur in the archive. The next
check needs independent observations, a wider range of signal strengths
and a review budget fixed before examining those data.

We specified F43–45 in `4ca747f`, F47 in `861b2b4` and F49 in
`8f4b1c3`. Use the [FG and PG inputs](fg.md#reproduce) and
[FFTW and CUDA setup](refined-search.md#reproduce). The runs used
Python 3.10.12, NumPy 1.21.5 and an RTX 4060. Packed files use
about 1.36 GiB. Only the 51 triggered noise checks appear in the
score tables. The [noise table](../results/drift-noise.csv) retains
the denominator.

```sh
make -f scripts/dual.mk out/refine-search
python3 -m experiments.interruption_inputs
out/refine-search interruptions
python3 -m experiments.interruption_scores > out/interruption-scores.csv
python3 -m experiments.track_reference --interruptions > out/interruption-reference.csv
python3 -m experiments.interruption_inputs --reach
out/refine-search reach
python3 -m experiments.interruption_scores --reach > out/reach-scores.csv
python3 -m experiments.track_reference --reach > out/reach-reference.csv
python3 -m experiments.interruption_inputs --reserve
out/refine-search reserve
python3 -m experiments.interruption_scores --reserve > out/reserve-scores.csv
for file in interruption-scores interruption-reference reach-scores reach-reference reserve-scores
do
    cmp "out/$file.csv" "results/$file.csv" || exit 1
done
```

Double-precision NumPy agreed on rate and bin for all [70 initial](../results/interruption-reference.csv)
and [84 wider-window](../results/reach-reference.csv) coarse and fine
winners on the first placement of FG00091 and PG0009 across the seven
shapes. Absolute power differences stayed below 0.00025. Different
hardware or FFT libraries can change scores.

These summaries run offline with the checked-in scores and NumPy.

```sh
mkdir -p out
python3 -m experiments.interruption_analysis > out/interruption-summary.csv
python3 -m experiments.interruption_analysis --reach > out/reach-summary.csv
python3 -m experiments.shared_slot > out/shared-slot.csv
python3 -m experiments.burst_masks > out/burst-masks.csv
python3 -m experiments.impact > out/impact.csv
for file in interruption-summary reach-summary shared-slot burst-masks impact
do
    cmp "out/$file.csv" "results/$file.csv" || exit 1
done
```
