# Can we separate a weak signal from a moving neighbour?

**Two tones can share a frequency halfway through the recording and
still be distinguishable.** Our previous search and two simpler changes
never localised both members of these 120 pairs. Following the first
peak through the recording recovered both in **49 cases**.

This is a standalone experiment on real Arecibo backgrounds with
known added signals. An extra candidate is valuable only if it points
to the right track. A single bright signal can fill both slots.

![Injected crossing and control counts](../results/crossing.svg)

The figure shows the first placement in one of the later curvature
tests. It illustrates a success. The bars include failures too.

## F37 · What information does the second search need?

We kept the [original primary search](refined-search.md) and its
threshold. If the best peak clears the cut, a second search looks for
another peak. Each method allows at most two reports. It differs only
in how much of the first peak to exclude. One frequency bin is 0.149 Hz.

- **Fixed** removes ±160 bins around the first midpoint, as in F36.
- **Narrow** removes just ±3 bins around the same midpoint.
- **Sweep** predicts where the first signal falls after each trial drift
  correction. It removes the entire swept interval plus three bins on
  each side for the whole recording.
- **Track** makes that prediction separately in each of 16 segments.
  It ignores power from the affected bins only during those segments.
  Two signals that cross may be distinguishable for the rest of the
  recording. Missing powers receive no replacement or rescaling.

We repeated the F36 placements. The primary and fixed results matched
the saved values. At 80 bins, tracking recovered 36/60 weak targets
against 10 for fixed. At 160 bins the counts were 32 vs 12. At 800
bins both gave 32. With just the bright injection, tracking and fixed
each produced one extra report across 60 inputs. Narrow gave two.

### Fresh placements on the same 15 FG recordings

Each row has eight placements per recording. Bright and weak energies
are 256 and 128 before sign quantisation. Success requires the weak
signal above threshold within half a bin and 0.01 Hz/s of its true
parameters, with no such match in the paired control. “Both” requires
two distinct correct peaks.
The first peak can be the weaker injection. The weak-only column uses
tracking on the same target with no added neighbour.

| Midpoint gap | Weak alone | Fixed | Narrow | Sweep | Track | Both with track |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0, crossing | 70 | 21 | 21 | 21 | 52 | 49 |
| 8 bins, crossing | 75 | 22 | 73 | 22 | 61 | 58 |
| 32 bins, crossing | 74 | 24 | 72 | 24 | 59 | 55 |
| 80 bins, 29 crossings | 71 | 23 | 66 | 52 | 68 | 64 |
| 8 bins, parallel | 56 | 1 | 62 | 56 | 58 | 55 |

The narrower fixed rule helped at nonzero gaps. At eight bins in
crossing trials, tracking gained one and lost 13 relative to narrow.
At zero gap only tracking could separate both signals. Compared with
fixed it recovered **31 of 99 weak misses** and lost none. The larger
joint count also includes cases where the primary already found the
weak signal. We separated both on at least one placement on each of
the 15 recordings. Adding a neighbour changes the sign quantisation
and which drift gets refined. This can even increase recovery.

## F38 · What if the bright neighbour is much stronger?

With the same phases and placements we increased only the neighbour's
energy. A narrow fixed rule can report the bright signal again at a
different trial rate. To measure that risk we repeated the search on
the exact same backgrounds with the weak target omitted.

| Bright to weak energy | 8-bin crossing, narrow / track | 8-bin parallel, narrow / track | Bright only, extra reports, narrow / track |
| --- | ---: | ---: | ---: |
| 2 to 1 | 73 / 61 | 62 / 58 | 11 / 2 |
| 8 to 1 | 12 / 61 | 20 / 57 | 120 / 2 |
| 32 to 1 | 0 / 58 | 0 / 68 | 120 / 0 |

Each count is out of 120. No brighter-only peak matched an absent weak
target in these tests. A report on a recording with one added tone
could also arise from the original background. All 15 unmodified FG
inputs stayed below threshold. In 4,096 synthetic F33 noise checks the
same 51 primary alerts produced 53 total reports under each method.
The primary trigger rate is fixed by construction. We did not equalise
the number of reports after a trigger.

[All F37 and F38 trials](../results/track-scores.csv) · [Paired gains and losses](../results/impact.csv)

## F41 · A straight line can fit the wrong part of a curve

We moved to four PG recordings with 16 placements each. The bright
signal carried 32 times the weak energy. Its frequency followed a
straight drift plus a quadratic term. The bend is zero at the midpoint
and reaches the stated magnitude at both ends of the 107.37 s input.
Only the neighbour bends. Both weak targets stay linear.

| Bend at the ends | Track, gap 0 | Track, gap 8 | Extra track reports on brighter-only controls |
| --- | ---: | ---: | ---: |
| 0 | 20 | 23 | 0 |
| 1 bin (0.15 Hz) | 17 | 16 | 0 |
| 4 bins (0.60 Hz) | 0 | 0 | 64 |
| 16 bins (2.38 Hz) | 0 | 0 | 64 |

All counts are out of 64. Fixed, narrow and sweep recovered zero weak
targets across these cases. Without the neighbour the two weak targets
were recovered 25 and 31 times. All four unmodified backgrounds were
below threshold. The [failed cases](../results/curve-scores.csv)
motivated the following test.

## F42 · Can we measure the bend without knowing the answer?

We tried two changes. **Wide** increases the linear track's padding
from three bins to 20. **Fit** estimates a quadratic path and keeps
the three-bin allowance. Neither sees the injected parameters.

At the first winner's drift correction, find the strongest bin within
32 bins of the winner in each segment. Use segment powers above 12 in
units of mean noise power. Fit offsets against normalised time and its
square by least squares on the CPU. Require at least eight points and
coverage in both outer quarters. Reject coefficients larger than 64
bins in magnitude. If the fit fails, keep the straight path. On each
GPU trial, shift the prediction by the difference in trial drift and
exclude the range between each segment's endpoints. The allowance
includes the maximum deviation of the quadratic from its chord.
Only the exclusion changes. The original primary report stays as
measured and the weak search still assumes a straight drift.

### Replay of the four PG recordings

The fitted search recovered 18/64 at the common midpoint for each
of the two bends that defeated the straight search. At eight bins
separation it recovered 23/64 at four bins of bend and 24/64 at 16.
Wide gave 6/64 and 2/64 respectively. On the bright-only controls
at 16 bins of bend, straight gave 64 extra reports, wide 45 and fit
zero. These are the examples that led us to design the fit.

### Fresh placements on 15 FG recordings

Each entry compares **straight / wide / fitted** on the same 60
placements. Counts in the middle columns measure correct weak targets.
The right column counts extra reports when only the bright tone is
added. Lower is better in that column.

| Energy ratio | Bend in bins | Shared midpoint | Eight bins apart | Extra reports on controls |
| --- | ---: | ---: | ---: | ---: |
| 8 to 1 | 0 | 23 / 8 / 23 | 21 / 9 / 21 | 0 / 0 / 0 |
| 8 to 1 | 4 | 1 / 9 / 29 | 3 / 6 / 24 | 59 / 3 / 3 |
| 8 to 1 | 16 | 0 / 7 / 24 | 0 / 7 / 23 | 60 / 38 / 3 |
| 32 to 1 | 0 | 26 / 9 / 25 | 22 / 9 / 22 | 1 / 1 / 2 |
| 32 to 1 | 4 | 0 / 11 / 26 | 0 / 6 / 20 | 60 / 2 / 2 |
| 32 to 1 | 16 | 0 / 3 / 25 | 0 / 2 / 21 | 60 / 50 / 2 |

In the last row at a shared midpoint, the fit gained 25 targets over
straight and 22 over wide, with no losses. Gains over straight occurred
on 13 of 15 recordings, ranging from zero to four per recording.
The fit also lost one recovery against straight with a straight 32-to-1
neighbour at zero gap. The weak-only counts with fitting enabled were
38 and 34 out of 60 at zero and eight bins. No control matched an absent
weak target. All 51 synthetic primary triggers fell back to linear and
gave 53 reports in total out of the same 4,096 noise checks.

### What this establishes

The [paired results](../results/fit-scores.csv) show the effect of a
chosen signal shape on localisation and review load. A linear neighbour
can be a better model on straight signals. The fit was designed after
seeing F41 and we tested it on exactly quadratic disturbances. Repeated
placements share signs, restored magnitudes and control inputs. The FG
and PG samples are selected benchmarks. We cannot infer how often this
occurs on the sky, whether a source was intentionally hidden, or how
many archived observations contain such signals. The [follow-up](interruptions.md)
tested changing strength, brief gaps and more complex motion. It also
checked how the report thresholds transferred between recordings.

## Reproduce

The [protocol](track-protocol.md) is split across `e5a7646`, `8e5dc59`
and `3e3264d` for these tests. See the [input preparation](fg.md#reproduce)
for the pinned 15 FG and four PG backgrounds and the [GPU setup](refined-search.md#reproduce)
for FFTW and CUDA. The three independent runs below store about 1.3 GiB
of packed fixtures in ignored directories. We used Python 3.10.12,
NumPy 1.21.5, CUDA 12.6 and the RTX 4060. This experiment measures
localisation and candidate load. The F32 timing excludes the extra search.

The [scorer](../experiments/track_scores.py) regenerates the inputs,
checks saved replays and includes only triggered noise rows in the
output. Use the [noise table](../results/drift-noise.csv) for the
complete denominator and calibration. Columns ending in `absent`
indicate a control match, `positive` a correct weak localisation without
a control match, and `both` two distinct localisations on straight pairs.
Scores below the cut remain visible. The `bend` column is signed.
The `crossing` and `both` fields apply only to pairs of straight signals.
The fit table gives offsets in bins as a + b u + c u² for time u
from −1 to 1, relative to the measured primary line.

```sh
make -f scripts/dual.mk out/refine-search
python3 -m experiments.track_inputs
out/refine-search tracks
python3 -m experiments.track_scores > out/track-scores.csv
python3 -m experiments.track_reference > out/track-reference.csv
python3 -m experiments.track_inputs --curves
out/refine-search curves
python3 -m experiments.track_scores --curves > out/curve-scores.csv
python3 -m experiments.track_inputs --fit
out/refine-search fit
python3 -m experiments.track_scores --fit > out/fit-scores.csv
python3 -m experiments.track_reference --fit > out/fit-reference.csv
python3 -m experiments.track_plot > out/crossing.svg
python3 -m experiments.impact > out/impact.csv
for file in track-scores.csv track-reference.csv curve-scores.csv fit-scores.csv fit-reference.csv crossing.svg impact.csv
do
    cmp "out/$file" "results/$file" || exit 1
done
```

The [NumPy reference](../experiments/track_reference.py) searched the
coarse grid and each selected fine neighbourhood for six examples in
each of the [straight](../results/track-reference.csv)
and [fit](../results/fit-reference.csv) comparisons. The 108 coarse
and refined winners agreed on bin and rate, with absolute power
differences below 0.00036. The six fitted cases also reproduced the
segment counts and coefficients. Other FFT libraries or devices may
change scores. Verify on the intended hardware before using these cuts.
