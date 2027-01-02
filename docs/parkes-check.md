# F31 · Do the Parkes edge misses repeat on another pulsar?

**Yes. All ten additional dates showed more pulse-profile matches 8 MHz
inside each subband than at its outermost channel.** This held for both
edges on both pulsars. A match means that the profile resembled the
local reference and arrived at the expected phase for a dispersed pulse.

![Upper and lower edge tests on ten separate visits](../results/parkes-edges.svg)

## What repeated?

Each row below compares 21 subbands on five dates for one pulsar. The
denominator is 105 subband visits. Gains and losses compare channels
8 MHz inward with the corresponding outermost channels on the same
date. Moving inward changes the frequency observed.

| Pulsar | Edge | Outermost | 1 MHz in | 8 MHz in | Gained | Lost |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| J0835−4510 (Vela) | Lower | 27 | 39 | 58 | 31 | 0 |
| J0835−4510 | Upper | 6 | 18 | 50 | 44 | 0 |
| J1644−4559 | Lower | 2 | 14 | 41 | 39 | 0 |
| J1644−4559 | Upper | 0 | 4 | 47 | 47 | 0 |

In the [earlier Vela study](returns.md) the upper-edge comparison was
5 against 42. The new observations reproduce the direction of that
difference. At 1 MHz inward the improvement was smaller. For example,
on Vela's upper edge 15 pairs gained a match and three lost one.

## Could the lag condition explain the result?

We removed the timing requirement for a separate check. For the upper
edge, Vela then gave 22 matches against 50 at 8 MHz inward. J1644−4559
gave 1 against 47. Timing matters, especially for Vela, and leaves a
substantial difference in profile similarity. Every required channel
had positive weight and finite varying data in every eligible row.
Shifting the expected arrival by a quarter turn gave zero matches.

The [UWL instrument paper, p. 17](https://arxiv.org/pdf/1911.00656#page=17)
describes excluding 5 MHz on each side of a boundary in an earlier
workflow to mitigate aliasing. Our measurements cannot identify the
cause or the treatment of these 2026 files. The test uses folded
profiles. The passband, noise, interference, calibration and processing
can all affect a correlation. The same source, reference profile and
receiver recur in many rows. The 105 pairs cannot be treated as
independent astronomical sources. We have no evidence here of a missing
celestial object.

## Sample and selection check

We screened public P595 collection indexes and headers for unused
1,024-bin, 3,328-channel AABBCRCI recordings with five rows and
DEDISP = 0. We fixed [ten file IDs](validation-protocol.md) in
`791170f` before analysing the profiles. Five are additional Vela
dates in June and July 2026. Five are J1644−4559 dates in September
through December. This is a convenience sample.

**A discrepancy in the selection rule.** On 3 December we listed the
04:09:37 UTC observation although the written tie rule would select
04:00:32. We kept the named files for the table and checked the
[earlier scan](../results/parkes-alternate.csv) separately. Substituting
it gives the same upper-edge totals of 0, 4 and 47. The lower-edge
totals become 2, 12 and 40. Both comparisons still improve on every
date at 8 MHz. The two scans count as one date.

We used F30's 21 subbands (indices 0–2 and 8–25 from 704 MHz) and
a reference 63.5 MHz above each lower boundary. For the first four
SUBINT rows, keep durations ≥10 s. The resulting exposures range from
90.0 to 120.0 seconds. Restore AA and BB with scale and offset
before summing, then compute circular cross-correlation. Require a
peak ≥0.8 and a wrapped lag within four bins of the dispersion curve,
in a strict majority of eligible rows. We used DM 67.7 pc cm⁻³ for
Vela as before and 478.8 from the J1644−4559 header. The
[per-channel table](../results/parkes-check.csv) includes exposure,
availability and counts under both rules.

## F39 · Could distance from the reference explain the result?

**The difference persists at equal reference distances.** In F31, a
channel eight steps inward was also closer to the reference. This could
make its profile more similar. We changed the reference and compared two
channels on opposite sides of it, equally far away in MHz. For the
uppermost channel compare indices 127 and 65 against 96. For the lowest
compare 0 and 62 against 31. All indices start at zero within a subband.
Move each member of a pair towards the reference by the same number of
1 MHz steps. Timing predictions still use each channel's actual frequency.

| Source | Edge | Outermost vs interior | Interior only | Edge only | 4 MHz in vs interior | 8 MHz in vs interior |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Vela | Lower | 18 vs 56 | 40 | 2 | 48 vs 51 | 54 vs 58 |
| Vela | Upper | 7 vs 58 | 51 | 0 | 57 vs 57 | 57 vs 60 |
| J1644−4559 | Lower | 0 vs 50 | 50 | 0 | 32 vs 45 | 38 vs 50 |
| J1644−4559 | Upper | 1 vs 55 | 54 | 0 | 49 vs 54 | 51 vs 57 |

Each count is out of 105 for that pulsar. The two “only” columns refer
to the outermost comparison. The counts differ from F31 because the
reference and comparison channels changed. Reusing F31's reference
reproduced every original result at steps 0, 1 and 8. Substituting the
earlier 3 December scan changes the J1644−4559 upper interior count at
step zero from 55 to 54 and leaves the other outermost totals unchanged.

Across the [17 offsets](../results/edge-distance.csv), the interior
partner won on every date on both sides at steps 0 through 3. At step 4
the pattern varied. Vela's upper counts tied with eight gains and eight
losses. This is a description of the observed curve. It does not locate
a cut to apply to other observations. For the outermost upper channel,
dropping the timing condition gave 24 vs 58 for Vela and 3 vs 56 for
J1644−4559. No quarter-turn control passed. Equal frequency separations
leave differences in pulse shape, noise, scattering, interference and
dispersion smearing possible. These are the same recordings as F31.

## F40 · Do the stored weights or timing choice distinguish the edges?

Across the ten named files, all **1,014 combinations of an eligible row
and a subband** had constant, positive DAT_WTS across their 128 channels.
This check covers all 26 subbands and 39 usable rows. The [per-file
audit](../results/parkes-weights.csv) includes the 104 combinations in
the alternate scan separately. All HISTORY entries for CAL_MTHD and
RFI_MTHD read `NONE`. The headers alone cannot establish what processing
occurred or whether users are expected to apply a separate mask.

We noticed that Vela's SUBINT DM is about 67.97 pc cm⁻³. Our earlier
choice was 67.7. The [sensitivity check](../results/parkes-dm.csv)
used the exact stored values for both sources. None of 5,460 decisions
changed across the ten visits, and none changed on the alternate scan.
This covers the F31 distances plus the F39 pairs at steps 0, 4, 5, 8
and 16. Many reuse the same channels. See the [design](track-protocol.md)
and the [one-page question for technical review](parkes-edge-question.pdf).

The [follow-up on averaging](parkes-average.md) tests the effect
on integrated profiles and identifies the one subband where the
choice changed the threshold decision.

## Reproduce and credit

Follow the [P595 Python setup](p595.md#reproduce). The first two
commands retrieve about 1.2 GB in total. Each download stops at a
row boundary and is checked against the [manifest](../results/parkes-visits.csv).
The last manifest row is the alternate scan. Omit `--download` for
subsequent runs. The figure and tests work offline.

```sh
mkdir -p out
python3 -m experiments.parkes_check --download > out/parkes-check.csv
python3 -m experiments.parkes_check --alternate --download > out/parkes-alternate.csv
cmp out/parkes-check.csv results/parkes-check.csv
cmp out/parkes-alternate.csv results/parkes-alternate.csv
python3 -m experiments.edge_plot > out/parkes-edges.svg
cmp out/parkes-edges.svg results/parkes-edges.svg
python3 -m unittest tests.findings.test_f31_replication
python3 -m experiments.edge_distance > out/edge-distance.csv
cmp out/edge-distance.csv results/edge-distance.csv
python3 -m experiments.parkes_headers weights > out/parkes-weights.csv
python3 -m experiments.parkes_headers dm > out/parkes-dm.csv
python3 -m unittest tests.findings.test_f39_distances tests.findings.test_f40_weights
# Optional PDF from the verified results tables, tested with ReportLab 3.6.8
python3 -m experiments.parkes_brief
```

Hobbs, G., Hollow, R., Dai, S., Zic, A., Mandow, R., Kaur, D., Ling, W.,
and Pritchard, J. (2026). Parkes observations for project P595 semester
[2026APRS_25](https://doi.org/10.25919/g30m-yw47),
[2026APRS_28](https://doi.org/10.25919/qap7-b121),
[2026APRS_29](https://doi.org/10.25919/9qmq-dw28),
[2026APRS_30](https://doi.org/10.25919/tyag-6h42),
[2026APRS_31](https://doi.org/10.25919/zp01-ze06) and
[2026APRS_48](https://doi.org/10.25919/1emk-ns31).

Hobbs, G., Hollow, R., Dai, S., Zic, A., and Pritchard, J. (2026).
Parkes observations for project P595 semester
[2026OCTS_20](https://doi.org/10.25919/d7wm-f277),
[2026OCTS_24](https://doi.org/10.25919/bq7f-bn71),
[2026OCTS_25](https://doi.org/10.25919/t43h-8411) and
[2026OCTS_27](https://doi.org/10.25919/9dc8-qb36).

All v1, CSIRO Data Collection, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Accessed 29 December 2026. Radio Sky derived the tables and figure
from selected rows. We thank the [PULSE@Parkes](https://research.csiro.au/pulseatparkes/data-analysis/)
participants and Murriyang on Wiradjuri Country.
