# F17 · A longer pulse window can shrink the planned search

Two of the [15 FG workunits](fg.md) missed the injected half-second
period even when v8 finished the short drift search. They had the largest
pointing changes. We found a discrepancy in the way v8 plans pulse
searches when asked to integrate multiple beam crossings. **It is absent
at the one-beam setting in all 15 original headers.** The two original
misses and the planning discrepancy have different explanations.

## Why the original period was out of reach

In the [pinned v8 tree](client.md), `client/seti_header.cpp` lines 79–107
scale the beam width by receiver reference frequency divided by subband
centre. In `client/analyzePoT.cpp` lines 597–600, 629–633 and 646–690,
the time spent traversing a beam sets the length of a power versus time
segment. The pulse folds in `client/pulsefind.cpp` lines 1161–1178 and
1382–1403 start at three repetitions. The longest trial period is about
one third of the segment duration, subject to integer rounding.

| Workunit | Pointing change | One-beam segment | Nominal cycles at 0.5 s | Matching pulse reports |
| --- | ---: | ---: | ---: | ---: |
| FG24857 | 2.486° | 2.161 s | 4.32 | 2 |
| FG53024 | 5.302° | 1.013 s | 2.03 | 0 |
| FG76516 | 7.652° | 0.701 s | 1.40 | 0 |

We [replayed the same samples](../results/pulse-window.csv), changing
only the angle in the header as a diagnostic. Substituting FG24857's
angle restored two matches in FG53024 and none in FG76516. Giving
FG24857 the highest angle removed both its matches. Changing the angle
can affect multiple search settings. A long enough segment alone does
not guarantee a detection. All controls without the periodic carrier
returned zero matches.

## A second issue in FFT selection

Setting `pulse_beams` to four extended the nominal segments to 4.053
and 2.804 seconds. Both still missed. Inspecting `GenChirpFftPairs`
in `client/chirpfft.cpp` lines 79–113 revealed a difference between
planning and execution. Let L be the number of time bins for a given FFT,
A the number of beam widths traversed and B the requested beam count.
For these fast scans A exceeds B.

| Step | Approximate bins per segment, before rounding |
| --- | --- |
| FFT eligibility and threshold planning | L / (A × B) |
| Segment passed to pulse finder | L × B / A |

At B = 4 these lengths differ by a factor of **16**. Short estimated
segments can exclude FFT lengths before the detector sees them. A
[separate local build](../scripts/prepare-pulse.py) substitutes
max(1, A / B) for A × B in three eligibility calculations. It leaves
the chirp grid in `CalcChirpSteps`, the pulse finder, thresholds and
stock reporting code unchanged. We use positive integer B and the pinned
workunits only. This is an exploratory test of one code path.

| Four-beam input | Stock matches | Revised matches | Revised first 30 | Revised spread |
| --- | ---: | ---: | ---: | ---: |
| FG53024 | 0 | 15 | 14 | 9 |
| FG76516 | 0 | 4 | 4 | 2 |

[Both builds](../results/pulse-plan.csv) used identical inputs for each
comparison. Recovered pulses used FFT lengths 128 and 256, plus 512 on
FG53024. The spread column replays the saved records offline with the
[bounded selector](lab.md). Pulse reports have no additional per-type
cut here. All six one-beam comparisons, including FG24857 and matched
controls, produced byte-identical detection records. Neither four-beam
control produced a match.

## What failed next

We kept the planner unchanged and tried [two more period and frequency
pairs](../results/pulse-challenge.csv) on both backgrounds at four beams.
The 0.425 s train at 3,741.5 Hz survived in both first-30 lists with the
revised build. The 0.8 s train at 3,216.25 Hz failed in both. Stock
recovered neither pair. All target-absent controls were clear. Frequency
and period changed together, so this does not isolate the cause of the
longer-period misses.

These tests used a synthetic carrier that stayed visible throughout the
workunit. A real point source might leave the beam. Searching a longer
interval can dilute its power or include additional interference. The
two backgrounds were selected because they failed. To estimate historical
impact we first need deployed configurations showing use of B other than
one, then representative workunits and tests with a moving beam envelope.
The default one-beam result gives no evidence of historical loss from
this discrepancy.

## Reproduce

Complete the [FG runs](fg.md#reproduce) first. The new executables run
locally with the standalone guard. The commands below add 10 header
replays, 10 planner comparisons and eight challenge runs. Omit `--run`
to re-score existing outputs. The checked-in tables also support the
[offline test](../tests/findings/test_f17_windows.py).

```sh
make -f scripts/pulse.mk -j4 out/pulse-plan/radio-sky
python3 -m experiments.pulse_window --run > out/pulse-window.csv
python3 -m experiments.pulse_window --planner --run > out/pulse-plan.csv
python3 -m experiments.pulse_challenge --run > out/pulse-challenge.csv
python3 -m unittest tests.findings.test_f17_windows
```
