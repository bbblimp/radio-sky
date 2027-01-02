# Can another visit correct a mistaken frequency?

**Yes, if the signal moves as predicted.** Among 256 simulated triples
the third observation corrected 58 pairs and spoiled 20. Reversing
the last part of the motion corrected only ten and spoiled 65. The
first two visits were identical in both cases.

## F64 · Forecast before looking

A signal confined to a short part of each pulse cycle produces
several plausible peaks [one clock frequency apart](clock-motion.md).
We used F59's phase-averaged search. Each initial pair has a grid
of 27 possible frequencies per visit around those alternatives.
Only pairs within eight Fourier bins of one another are eligible.
The phase can vary between visits.

A forecast makes the alternatives testable. With observations at
times 0, 1 and 1.5, a candidate moving from bin 100 to bin 106 should
reach bin 109. A rival pairing that puts the second visit near 97
predicts a third near 95.5. We measure the eight-gate spectrum at
the nearest quarter bin to each prediction. The algorithm gets no
independent frequency adjustment on the last visit.

We compare the original pair, adding the third power at the second
frequency (hold), and adding it at the forecast (predict). The latter
two can re-rank all eligible pairs. An alert earns a pair match only
if **both** frequencies are within half a bin of the injected ones
and the pulse-only control did not already match. A wrong pair is
an above-cut alert that fails localisation. Misses include both
wrong pairs and no alert. A supported triple also requires an
accurate third position and third power above a separate cut.

| Injected behaviour | Pair alone | Hold | Predict | Wrong pairs with prediction | Supported triples with prediction |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stationary | 164 | 167 | 168 | 83 | 150 |
| Continued motion | 130 | 117 | 168 | 87 | 158 |
| Reversed last step | 130 | 129 | 75 | 180 | 9 |
| No third carrier | 130 | 126 | 112 | 143 | Inapplicable |
| Clock slipped one gate | 130 | 122 | 164 | 91 | 149 |

The first three numerical columns count correctly localised pairs
out of 256. The moving case had 255 alerts for each method. With
prediction, 227 of these had third power above the cut, yet only
158 correctly located all three frequencies. When the last carrier
was absent, one alert passed both thresholds and its pair was wrong.

We fixed each cut to four exceedances per 256 pulse-only FG trials.
The pair, hold and predict methods triggered 4, 4 and 3 times on
256 TW pulse controls. Matching their alert counts to four on TW
itself gave the same 130, 117 and 168 pairs for continued motion.
The same power helped select the pair, so its threshold crossing
cannot independently confirm a signal.

## F65 · Require evidence before changing a pair

We drew new placements and kept exactly the same pair alerts for
every rule. We compared always accepting the re-ranked frequencies
with two ways to retain the original choice. One requires high
third power. The other requires an improvement in the **combined**
score over the original pair with its own forecast included. A
third peak can be strong while adding little reason to change a pair.

We set the pair cut on FG pulse controls. Separately, we calibrated
each guard on 256 FG cases with a carrier on visits one and two only.
Each requires a strict exceedance of the fifth-highest value.
The power and improvement cuts were 7.345 and 2.719. TW controls
gave six pair alerts, unchanged by design.

| Behaviour | Original | Always revise | Power guard | Improvement guard | Gained / lost vs original |
| --- | ---: | ---: | ---: | ---: | ---: |
| Stationary | 178 | 170 | 170 | 179 | 8 / 7 |
| Continued motion | 128 | 150 | 147 | **160** | 38 / 6 |
| Reversed last step | 128 | 83 | 100 | **105** | 3 / 26 |
| No third carrier | 128 | 119 | 129 | 128 | 3 / 3 |
| Clock slipped one gate | 128 | 172 | 169 | 169 | 42 / 1 |
| Independent last step | 128 | 109 | 122 | 122 | 15 / 21 |

Each row has 256 trials. With continued motion, the improvement
guard recovered 79 pairs on TW1–3 and 81 on TW4–6. It still gave
92 wrong pairs and four silent misses. Of the 160 correct pairs,
150 had a correct third position with power above the power cut.
When the third carrier disappeared the guard changed nine reports
and five correct pairs still had apparent third support. A report
should retain the original pair and flag the forecast assumption.
These results argue against automatic replacement on unknown motion.

## What was simulated?

Each experiment used two groups of three [FG workunits](fg.md) for
calibration and two groups of three [TW workunits](transfer.md)
for evaluation. Each group provided 128 blocks of 8,192 samples
per visit. We used F51's [pulse and carrier](clock-visits.md)
at 89.43 ms, duty 1/8, energy 48 and a half-cycle delay. We drew
the first displacement uniformly over ±8 bins except for stationary
trials. The slip adds or subtracts 1/8 of a rotation across the
third block. The independent step is a new draw over ±8 bins.
Pulse-only trials with the slip check the changed background.

These are simulated visits on reused signs. The headers do not
establish that the telescope revisited one source at those times.
The blocks share a handful of recordings. A forecast match cannot
identify the emitter or demonstrate a celestial repeat.

[Protocol](revisit-protocol.md) at `286adf1` and `0c079a8` ·
[F64 scores](../results/third-scores.csv) · [Counts](../results/third-summary.csv) ·
[F65 scores](../results/guard-scores.csv) · [Counts](../results/guard-summary.csv)

## Reproduce

Summaries and individual tests need Python, NumPy and the checked-in tables.

```sh
mkdir -p out
python3 -m experiments.third_scores > out/third-summary.csv
python3 -m experiments.visit_guard > out/guard-summary.csv
cmp results/third-summary.csv out/third-summary.csv
cmp results/guard-summary.csv out/guard-summary.csv
python3 -m unittest tests.findings.test_f64_third tests.findings.test_f65_guard
```

For the full simulation, first prepare the [FG and TW inputs](transfer.md#reproduce).

```sh
python3 -m experiments.third_visit --jobs 4 > out/third-scores.csv
python3 -m experiments.third_visit --guard --jobs 4 > out/guard-scores.csv
cmp results/third-scores.csv out/third-scores.csv
cmp results/guard-scores.csv out/guard-scores.csv
```
