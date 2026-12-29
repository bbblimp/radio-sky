# What can another visit recover?

**Eight of 13 channels that missed Vela in July matched on a later
observation.** Five of the eight matched on at least two later dates.
The most persistent misses had a striking spacing. Four fell on the last
1 MHz channel of successive 128 MHz receiver subbands.

![Five visits to Vela across the same 511 test channels](../results/vela-returns.svg)

## F26 · The same pulsar on five dates

We used the five public [Parkes P595 observations](p595.md) of
J0835−4510. These are real folded pulse profiles. The question is whether
a simple test recognises the dispersed pulse in each channel. The source
and approximate dispersion are known. This comparison cannot tell us
whether a hypothetical second transmitter was present.

| 2026 UTC | Usable rows | Matched out of 511 | New vs July | Lost vs July | Matched both |
| --- | ---: | ---: | ---: | ---: | ---: |
| 29 Jul | 4 | 498 | — | — | 498 |
| 6 Aug | 4 | 498 | 4 | 4 | 494 |
| 27 Aug | 3 | 500 | 5 | 3 | 495 |
| 18 Sep | 3 | 351 | 0 | 147 | 351 |
| 10 Dec | 4 | 486 | 7 | 19 | 479 |

Across all five visits 506 channels passed at least once, 503 at least
twice and 345 every time. In December 141 of September's misses passed.
September covered just 45 seconds from a much longer file. Exposure,
scintillation, signal strength, processing and interference can all
affect these results. A channel failing a profile test says little about
the cause. The 511 channels share a pulsar and a reference profile.

We chose 1,200.5–1,711.5 MHz in the [design](persistence-protocol.md)
at `1a1e3d3`. The 1,404.5 MHz reference automatically matches itself.
We keep it in the [per-channel table](../results/vela-returns.csv)
for auditing and exclude it from every recovery count.

- Take the first four archived SUBINT rows on each date and use rows
  lasting at least ten seconds. Require a positive weight and finite,
  varying data. All tested channels were available in every eligible row.
- Restore both power scales and offsets, add AA and BB, and measure the
  maximum normalised circular cross-correlation against the reference.
  Require a peak of at least 0.8 and a lag within four out of 1,024 phase
  bins of the predicted dispersion delay. Use the file's sample interval
  and DM 67.7 pc cm⁻³ from [earlier measurements](p595.md).
- Require a strict majority of rows on that date. A quarter-turn shift
  of the expected delay gave zero control matches. This checks a large
  timing error. It cannot measure blind-search false alarms. Five
  channel-row peaks passed correlation and failed timing. Removing the
  timing condition left all visit decisions unchanged.

## F30 · Do the misses follow subband edges?

The five persistent misses were **1,215.5, 1,343.5, 1,471.5, 1,599.5 and
1,626.5 MHz**. The first four align with an upper boundary of the UWL
receiver's 128 MHz subbands. The [UWL instrument paper, p. 17](https://arxiv.org/pdf/1911.00656#page=17)
describes excluding frequencies within 5 MHz of those boundaries to
limit aliasing in an earlier pulsar processing workflow. That is relevant
context. The configuration and processing history of these particular
P595 files still need confirmation.

We [fixed a follow-up](persistence-protocol.md) at `1ac124e` and excluded
all five subbands intersecting the original range. For the other 21 we
used the same dates and criteria with a local reference at 63.5 MHz above
each subband's lower boundary. Each comparison uses **105 pairs**, one per
subband per date. The channels were previously untested in F26. They share
the same observations. The local references change the task relative to
F26, so compare channels within each pair.

| Channel position | Matches | Gained vs edge | Lost vs edge | Neither passes |
| --- | ---: | ---: | ---: | ---: |
| Upper edge | 5 | — | — | — |
| 1 MHz inward | 21 | 16 | 0 | 84 |
| 8 MHz inward | 42 | 37 | 0 | 63 |
| Lower edge | 19 | — | — | — |
| 1 MHz inward | 26 | 9 | 2 | 77 |
| 8 MHz inward | 47 | 29 | 1 | 57 |

All six test channels per subband had usable data in all eligible rows.
The shifted control never matched. Requiring correlation alone gave 14
upper-edge matches and 42 at 8 MHz inward. The direction of the difference
persisted, even though the timing rule accounted for some failures.
Only four of the 21 upper edges ever matched across the five dates.
The [individual results](../results/subband-edges.csv) retain all failures,
including many subbands where both members missed. Moving inward changes
the observed frequency. These numbers describe the profiles and the
test, and cannot recover a signal unique to an edge channel.

**Question for Parkes.** Which subband edge mask or effective channel
weights, if any, were used for these P595 observations and the derived
teaching files? An answer would help interpret the uncertain outer
channel groups in [the axis comparison](p595.md). No question has been sent.

The [two-pulsar replication](parkes-check.md) follows these results on
ten additional dates, including a second source.

## Reproduce

Prepare the [five verified file prefixes and Astropy](p595.md#reproduce).
Use the environment where Astropy is installed. The plot and offline
tests need only the checked-in tables and NumPy.

```sh
python3 -m experiments.vela_returns > out/vela-returns.csv
cmp out/vela-returns.csv results/vela-returns.csv
python3 -m experiments.subband_edges > out/subband-edges.csv
cmp out/subband-edges.csv results/subband-edges.csv
python3 -m experiments.return_plot > out/vela-returns.svg
cmp out/vela-returns.svg results/vela-returns.svg
python3 -m unittest tests.findings.test_f26_returns tests.findings.test_f30_edges
```
