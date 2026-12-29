# Interpreting edge channels in Parkes P595 folded profiles

**Draft for technical review · 29 December 2026 · Unsent**

[One-page PDF](parkes-edge-question.pdf) with a second comparison at equal
reference distances and direct links to the CSIRO collections.

**Which channel weights or masks should an archive user apply at the
128 MHz subband boundaries of the 2026 P595 UWL folded profiles?**

I’m working on Radio Sky, an independent project checking which signals
we can recover from public radio observations. I started by following
Vela on different dates. Four of the five channels that consistently
failed my pulse-profile test fell at the upper ends of consecutive
subbands. I then checked 21 other subbands and repeated the test on
additional dates and a second pulsar.

| Additional observations | Outermost upper channel | 1 MHz inward | 8 MHz inward |
| --- | ---: | ---: | ---: |
| J0835−4510, five dates | 6/105 | 18/105 | 50/105 |
| J1644−4559, five dates | 0/105 | 4/105 | 47/105 |

These counts use channel 63 as the reference within each 128-channel
subband. As a check, I compared channels 127 and 65 to channel 96,
so both were 31 MHz from their reference. This gave 7 vs 58 matches
for Vela and 1 vs 55 for J1644−4559. In each eligible row, DAT_WTS
was constant across all 128 channels within a subband. These checks
cannot establish the cause.

[Hobbs et al., p. 17](https://arxiv.org/pdf/1911.00656#page=17)
describe an earlier workflow that excluded 5 MHz on either side of
boundaries. I would be grateful for a pointer to the appropriate
processing notes or contact for these P595 products. That would help
me decide how to handle the edge channels before averaging them.

For a concrete example, the [9 December J1644−4559 collection](https://doi.org/10.25919/9dc8-qb36)
contains `uwl_261209_044510.rf`. The upper channels matched in 0/21
subbands, rising to 10/21 at 8 MHz inward using reference channel 63.
The PDF uses the second comparison for this file. I took the first
four SUBINT rows and kept those lasting at least 10 s. In a strict
majority of eligible rows I required correlation ≥0.8 with the chosen
reference and a dispersion lag within four bins of the prediction.

[Observation list, method, selection check and data credits](parkes-check.md)
· [One figure across all dates](../results/parkes-edges.svg)
