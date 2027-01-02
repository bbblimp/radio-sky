# Which channels change a Parkes pulse average?

Removing five channels at each edge moved **six of 210 subband visits**
above our pulse-profile threshold, all in **2496–2624 MHz**. Five were
observations of J1644−4559 on five different dates. These are matches
to two known pulsars. We used the same observations as the
[individual channel check](parkes-check.md).

| F73 test | Vela / 105 | J1644−4559 / 105 | Gained / lost vs stored | Quarter-cycle control / 210 |
| --- | ---: | ---: | ---: | ---: |
| Use stored weights | 55 | 42 | — | 0 |
| Give every channel equal weight | 55 | 42 | 0 / 0 | 0 |
| Omit ten interior channels | 55 | 42 | 0 / 0 | 0 |
| Omit five at each edge | 56 | 47 | 6 / 0 | 0 |

The threshold result is concentrated in one band. Across all 210
visits to subbands, the median within-visit change in correlation was
positive in 100 and negative in 110. The median of those changes was
+0.0000075 for Vela and −0.0000179 for J1644−4559. This sample gives
little support for applying a universal mask. A threshold crossing
measures agreement between profiles. It cannot by itself identify
interference, verify calibration or measure telescope sensitivity.

## What we measured

The [protocol](switch-protocol.md) at `8a0fbc2` fixed the comparison
after the earlier channel tests. We used the first four SUBINT rows
of each of the [ten selected scans](../results/parkes-visits.csv)
and retained the 39 rows lasting at least ten seconds. For each of
21 subbands (0–2 and 8–25, counting from 704 MHz), we restored
the scales and offsets for AA and BB, added them and removed the
phase mean. We aligned each channel to the subband centre by a
fractional Fourier shift using the file dispersion measure, the
channel centre frequency and the recorded phase-bin duration.

Channels 56–71 supply a disjoint reference. Average the remaining
112 channels with their stored DAT_WTS values, then compare to
the reference by normalised correlation at zero lag. The channel
weights are constant within each row and subband. The uniform
average therefore gives the same answer. We separately omitted
0–4 and 123–127 or an equal number of interior channels, 24–28
and 99–103. Require correlation ≥0.8 in a strict majority of eligible
rows. Repeat with the reference displaced by 256 of 1,024 bins.
All indices start at zero.

[819 row measurements](../results/parkes-average.csv) ·
[Results by date](../results/parkes-average-summary.csv) ·
[Paired gains and losses](impact.md)

## Follow-up in subband 14

We selected this band **after** seeing the six gains. Commit
`e87d77c` fixed follow-up checks on both sides, each edge channel
individually, and the alternate scan on 3 December. The alternate
stays outside the ten-visit totals.

| Channel selection | Vela / 5 dates | J1644−4559 / 5 dates | Alternate J1644−4559 scan |
| --- | ---: | ---: | ---: |
| Stored | 4 | 0 | Miss |
| Omit bottom five only | 4 | 0 | Miss |
| Omit top five only | 5 | 1 | Miss |
| Omit both ends | 5 | 5 | Match |

No single deletion among those ten channels restored a J1644−4559
match on any of the five dates. For Vela on 9 July, removing
channel 124, 125 or 126 alone was enough. In the
[9 December J1644−4559 scan](https://doi.org/10.25919/9dc8-qb36)
the four correlations were 0.436, 0.479, 0.510 and 0.362 with
stored weights and 0.985, 0.994, 0.994 and 0.995 after removing
both ends. A useful next check is to repeat on independent dates
and on products processed with the recommended calibration and
interference treatment.

[Per-row values](../results/parkes-band14.csv) ·
[All deletions](../results/parkes-band14-summary.csv) ·
[Unsent one-page question](parkes-edge-question.pdf)

## Which products are available?

The [collection inventory](../results/parkes-inventory.csv) contains
126 entries. We inspected the first 63,360 bytes of 30 folded pulsar
files (`.rf`) and 23 separate calibration scans (`.cf`). The last
HISTORY row in all 53 lists CAL_MTHD as NONE. We identified no
calibrated counterpart in those entries. The [ATNF guide](https://www.atnf.csiro.au/observers/data/ppdu_guide.html#section2.4)
describes the file types. A separate calibration scan alone does
not tell us which processing an archive user should apply.

The [PSRCHIVE guide](https://psrchive.sourceforge.net/manuals/guide/design/weighted_means.shtml.html)
describes how weights affect integration and flagging.
[Hobbs et al., p. 17](https://arxiv.org/pdf/1911.00656#page=17)
describe a previous UWL workflow that excluded 5 MHz on either
side of subband boundaries. Its applicability to the 2026 P595
products is the [question for technical review](parkes-edge-question.md).

## Reproduce and credit

These are derived measurements of [PULSE@Parkes](https://research.csiro.au/pulseatparkes/data-analysis/)
P595 data from Murriyang. Credit to Hobbs, Hollow, Dai, Zic and
colleagues, CSIRO Data Collection, 2026, version 1,
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
See [all ten DOIs and acquisition details](parkes-check.md#reproduce-and-credit).
The original profiles were accessed on 29 December 2026 and the
additional headers on 2 January 2027.

The table checks use only Python, NumPy and saved results.

```sh
set -e
mkdir -p out
python3 -m experiments.parkes_average > out/parkes-average-summary.csv
python3 -m experiments.parkes_average --detail > out/parkes-band14-summary.csv
cmp out/parkes-average-summary.csv results/parkes-average-summary.csv
cmp out/parkes-band14-summary.csv results/parkes-band14-summary.csv
python3 -m unittest tests.findings.test_f73_average
```

For raw replay follow the [Astropy setup and both downloads](parkes-check.md#reproduce-and-credit),
including the alternate. The inventory reads collection listings and
short header prefixes via CSIRO. Its table records file identifiers
and prefix hashes. The optional brief uses ReportLab.

```sh
set -e
python3 -m experiments.parkes_inventory --download > out/parkes-inventory.csv
python3 -m experiments.parkes_average --measure > out/parkes-average.csv
python3 -m experiments.parkes_average --detail --measure > out/parkes-band14.csv
for f in parkes-inventory parkes-average parkes-band14
do
    cmp "out/$f.csv" "results/$f.csv"
done
python3 -m experiments.parkes_brief
cmp out/parkes-edge-question.pdf docs/parkes-edge-question.pdf
```
