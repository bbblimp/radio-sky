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

## F18 · Was a longer pulse window ever deployed?

**Every input we checked requested one beam crossing.** That makes the
four-beam case a useful regression test. Its historical relevance depends
on what the production splitter actually sent.

We inspected the [pinned upstream checkout](client.md) at
`5b28be211280b60d003c11c582568af25a358cd4` and the [FG archive](fg.md)
on 29 December 2026. The [inventory](../results/beam-history.csv) counts
tracked `.wu` and `.sah` files and analysis configuration XML separately.
Every recorded `pulse_beams` field was 1.0.

| Source | Appearances | Distinct input payloads |
| --- | ---: | ---: |
| Reference workunit | 32 | 1 |
| PG examples | 34 | 4 |
| Voyager examples | 2 | 2 |
| FG archive | 15 | 15 |
| Headers embedded in result files | 19 | Excluded |
| Analysis configurations with the field | 20 | Excluded |

We used SHA-256 of the decoded stored sample bytes, excluding any
padding after the declared count. We did not supply the [missing Voyager
bytes](voyager-tail.md). The two Voyager payloads are simultaneous
subbands. The **22 distinct inputs** are selected examples with repeated
copies and shared provenance. They cannot support a population confidence
bound. A separately inspected [2011 example in Mebro](https://github.com/rclmenezes/Mebro/blob/410b31f5ceb272362df92d404883cb580eab4aba/media/seti_work_unit#L649)
also has 1.0. We excluded it from the inventory because we checked only
the header and have no independent processing history.

Three pieces of evidence help interpret the setting.

- Upstream `checkin_notes` lines 1232–1243 describe adding analysis
  configuration 4 on 15 January 2004 with the value 1.0. Lines 1427–1439
  describe a temporary hard-coded 1.0 on 8 February. Lines 1469–1475
  describe the switch to reading the workunit configuration on 12 February.
- In `splitter_pfb/mb_splitter.cpp` lines 434–439 a root configuration
  comes from the database and can be selected explicitly. In
  `splitter_pfb/mb_wufiles.cpp` lines 102–114 and 169–207, the splitter
  fetches or builds a configuration keyed partly by pointing change and
  adjusts thresholds. The XML examples cannot enumerate the live rows.
- The [published front-end description, §IV.3](https://arxiv.org/html/2506.14718v1)
  describes a pulse segment spanning one crossing at half power, capped
  at 40,960 time samples, with adjacent segments overlapping by half.
  This agrees with the examples. Production counts would settle whether
  exceptions existed.

The [technical brief](review-brief.md) specifies the aggregate data that
would resolve the question. If all relevant client versions used one beam,
we can close this particular discrepancy for that population. Periods
outside the one-beam search window remain a separate sensitivity question.

With a clean pinned checkout and [verified FG archive](fg.md#reproduce),
run the following from the project root.

```sh
python3 -m experiments.beam_history > out/beam-history.csv
cmp out/beam-history.csv results/beam-history.csv
python3 -m unittest tests.findings.test_f18_history
```
