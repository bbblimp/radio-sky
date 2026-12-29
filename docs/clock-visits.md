# Can we distinguish a carrier from its clock offsets?

**On a new set of 384 simulated repeat visits, 248 carriers were
correctly identified after we refined both the pulse timing and the
frequency, up from 133.** Refining either alone helped much less.
We still saw 127 reports displaced by one clock frequency.

![Reported frequencies before and after timing and frequency refinement](../results/clock-offsets.svg)

The experiment adds a synthetic clock and known signals to [six
Arecibo workunits](transfer.md). Each simulated pair shares a carrier
frequency across two different backgrounds. The recordings themselves
have different sky and receiver histories. This tests a search under
controlled conditions. We have no evidence of a real clocked signal.

## F51 · What can a second visit tell us?

In [F48](pulse-blocks.md) many above-threshold reports were separated
from the injected frequency by multiples of the supplied pulse rate.
Here we asked what would happen if the carrier returned at the same
frequency. We paired TW1 with TW2, TW3 with TW4 and TW5 with TW6. Each
pair contributed 128 nonoverlapping blocks of 8,192 samples per visit,
about 0.839 seconds apiece.

We injected noise pulses every 89.43 ms with one-eighth duty cycle,
then sign-quantised the mixture. A coherent carrier preserves phase
within a visit. Pulse timing, noise and starting carrier phase were
independent between visits. We supplied the period and searched eight
possible phase windows at every frequency on the F48 quarter-bin grid.

The joint search keeps the best window **at each frequency** in each
visit, sums their normalised powers there, then reports one winner.
The louder-visit rule simply chooses the stronger peak, wherever it
occurs. The mistimed clock gains one rotation per block.

| Evaluation, 384 pairs per row | Whole blocks summed | First visit | Louder visit | Joint | Mistimed joint |
| --- | ---: | ---: | ---: | ---: | ---: |
| Alerts on unmodified signs | 8 | 4 | 5 | 7 | 6 |
| Alerts on pulse-only controls | 11 | 5 | 5 | 4 | 8 |
| Continuous carrier | 384 | 2 | 5 | 46 | 37 |
| Carrier during pulses | 1 | 7 | 18 | 46 | 0 |
| Half a cycle later | 18 | 80 | 127 | 158 | 0 |
| Half a cycle later, first visit only | 2 | 80 | 79 | 73 | 0 |

The first two rows count all alerts. The others require the winning
frequency within half an original bin (about 0.596 Hz) and no match
there in the pulse-only control. Each method had a **frozen threshold**
allowing six alerts in 384 calibration pairs from the six earliest
[FG recordings](fg.md), paired in time order. Energy is 48 per active
visit before sign quantisation. The first-visit comparison therefore
also changes how much signal is available.

For a persistent delayed carrier, combining the visits gained 101 and
lost 23 relative to the first visit. Each of the three recording pairs
improved. Relative to choosing the louder of two visits it gained 69
and lost 38. When the signal vanished before the second visit, the
joint search gained 14 and lost 21 against the first visit. The
whole-block search remained the best option for a continuous carrier.

Of 369 joint alerts on returning delayed carriers, 207 were displaced
by ±1 to ±4 multiples of the pulse rate, about 11.18 Hz per step.
We therefore tried to resolve that ambiguity directly in F53.

## F52 · Search across phase resets

If the carrier restarts with an independent phase on every rotation,
combining complex voltages across rotations can cancel the signal.
Instead we summed Fourier powers over individual gate openings,
including partial ones, and divided by the total sample count. We
used the same gate and frequency choices in both visits as for F51,
with independent gate selection per visit. Short autocorrelations
allow a single long transform of the sum. We checked it against
separate transforms of every opening.

An opening lasts about 11.18 ms. We also scored a **coarse match**
within half its inverse duration, about 44.73 Hz or 37.52 original
bins. That range is about 75 times wider than the precise tolerance.
Each measure excludes control matches within its own tolerance.

| Independent phase per rotation, 384 pairs | Joint precise | Power sum precise | Joint coarse | Power sum coarse | Mistimed power sum coarse |
| --- | ---: | ---: | ---: | ---: | ---: |
| During pulse, energy 48 | 0 | 1 | 7 | 31 | 0 |
| Half-cycle delay, energy 48 | 2 | 15 | 83 | 281 | 4 |
| During pulse, energy 192 | 6 | 26 | 248 | 370 | 54 |
| Half-cycle delay, energy 192 | 15 | 27 | 381 | 384 | 359 |

At frozen thresholds the joint, power and mistimed power searches
issued 4, 6 and 10 alerts on the pulse-only controls. When we set
cuts retrospectively for six each, the lower-energy delayed case gave
95, 281 and 4 coarse matches. The power search can flag a region for
follow-up, with limited precision. At high energy the wrong clock
also found the region frequently. A coarse match alone gives little
evidence of clock synchronisation.

[Individual winning peaks](../results/visit-scores.csv) · [F51 and F52 results](../results/visit-summary.csv)

## F53 · Refine both the timing and frequency

We fixed a new [design](transfer-protocol.md) after F51 and drew fresh
injections on the same backgrounds. Starting at the joint winner,
we tested the original frequency and offsets of ±1 to ±4 pulse rates,
allowing a further quarter-bin adjustment in either direction. For
timing refinement we increased the number of possible starts from 8
to 32 while retaining the one-eighth-cycle window. The timing-only
comparison permits the quarter-bin adjustment at the original peak.
The search still returns at most one report.

| Returning delayed carrier | Frozen control alerts | Frozen correct | Equal-load correct | Equal-load clock offsets |
| --- | ---: | ---: | ---: | ---: |
| Original joint search | 1 | 133 | 133 | 235 |
| Test clock offsets | 1 | 147 | 148 | 219 |
| Refine pulse timing | 4 | 135 | 135 | 243 |
| Refine both | 7 | 248 | 248 | 133 |

Each row has 384 injected pairs and 384 controls. The chart and final
two columns use a descriptive comparison at six alerts each, set on
the evaluation controls themselves. The frozen counts show how the
calibration transferred before this adjustment.

At equal load, refining both gained 154 and lost 39. Of the gains,
145 had previously landed near a clock offset. All 39 losses moved
from the carrier to an offset. The three pairs improved from 40 to
84, 49 to 86 and 44 to 78 out of 128 respectively. Omitting the
entire pair containing TW4 leaves 84 versus 162 out of 256 at the
original cuts. During the pulse, correct matches rose from 51 to 89
at equal load. With phase resets during pulses, both searches missed
every precise match.

[Fresh peaks](../results/phase-scores.csv) · [F53 results](../results/phase-summary.csv)
· [Individual gains and losses](../results/impact.csv)

In the [follow-up](clock-motion.md) we changed the clock period
and shifted the carrier between visits. We scored the first visit
and both visits separately.

## What remains uncertain?

The 384 pairs share six backgrounds from four dates. These experiments
assume a known period, no dispersion or drift and exactly the same
baseband frequency across visits. They do not simulate finding an
unknown clock or associating sky positions. A realistic comparison
needs frequency uncertainty and period errors. The clock or search
window can cause the offsets. They reveal no intent.

## Reproduce

Start with the [older workunits and FG inputs](transfer.md#reproduce).
The [protocol](transfer-protocol.md) was recorded in `b57a1b5` for
F51–52 and `72cf148` for F53. We used Python 3.10.12 and NumPy
1.21.5. The scores reproduced with three and four workers.

```sh
mkdir -p out
python3 -m experiments.visit_search --jobs 4 > out/visit-scores.csv
python3 -m experiments.phase_search --jobs 4 > out/phase-scores.csv
cmp out/visit-scores.csv results/visit-scores.csv
cmp out/phase-scores.csv results/phase-scores.csv
```

The remaining steps use the committed scores and work offline.
Columns ending in `_mask` encode hit flags as hexadecimal bytes,
least significant bit first in each byte. Block order follows the
listed pairs. A coarse and a precise match can have different control
vetoes. The `omit_TW4` rows retain the original cuts.

```sh
mkdir -p out
python3 -m experiments.visit_scores > out/visit-summary.csv
python3 -m experiments.phase_search --summary > out/phase-summary.csv
python3 -m experiments.phase_plot > out/clock-offsets.svg
cmp out/visit-summary.csv results/visit-summary.csv
cmp out/phase-summary.csv results/phase-summary.csv
cmp out/clock-offsets.svg results/clock-offsets.svg
python3 -m unittest tests.findings.test_f51_visits tests.findings.test_f52_rotations tests.findings.test_f53_phase
```
