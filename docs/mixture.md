# Can we control review workload across signal strengths?

**Pooling several strengths for calibration reduced extra reports from
323 to 55 across 1,400 controls. It also lost 210 continuous targets
and every short central burst.** We would keep the original rule as a
comparison while developing a better way to distinguish repeated peaks
from weak signals.

## F58 · Calibrate on a mixture of neighbours

We reused the [F50 experiment](transfer.md) with fresh placements
on the [15 FG recordings](fg.md). The five earliest recordings supplied
eight placements each. Each placement contributed seven bright-only
shapes at three ratios of bright to weak energy, 4×, 16× and 64×.
The other ten recordings supplied four placements each, with additional
ratios of 8× and 32×. The weak energy was 128 before sign quantisation.

We preserved the first report and the [single shared slot](interruptions.md)
for a second report. Filter 8 removes more of the spectrum around
measured peaks. Filter 12 gets the slot if filter 8 declines. The
numbers identify the minimum segment powers for masking. The
thresholds below govern the final report score.

- **Original** uses the F49 cuts trained at 16×.
- **Pooled** spends 21 reports on filter 8, then 21 more on filter 12
  across the remaining calibration controls.
- **Conditional** divides the calibration data into three equal groups
  by measured primary score. It spends seven plus seven reports within
  each group. Each input, including the matching control, selects a
  group based solely on its own measured score.

| Calibration | Filter 8 cut | Filter 12 cut | Extras on calibration controls |
| --- | ---: | ---: | ---: |
| Original | 49.560 | 78.486 | 165/840 |
| Pooled | 72.734 | 124.718 | 42/840 |
| Primary below 226.235 | 77.399 | 151.297 | 14/280 |
| Primary from 226.235 to below 799.580 | 75.878 | 73.324 | 14/280 |
| Primary at least 799.580 | 50.116 | 49.919 | 14/280 |

The [full precision cuts](../results/mixture-cuts.csv) matter for
replay. The last two rows allow a lower second threshold than the
first. F54's early rejection for identical masks assumes the opposite
ordering. We computed both winners and applied the rules offline.
An implementation reusing the first winner would still need to test
it against the second threshold. The original GPU policy is unchanged.

### Workload and continuous carriers on the ten evaluation recordings

Each entry gives **extra reports on bright-only controls / weak targets
recovered in paired trials**, each out of 280.

| Bright energy ratio | Original | Pooled | Conditional |
| --- | ---: | ---: | ---: |
| 4× | 114 / 99 | 29 / 62 | 18 / 51 |
| 8× | 68 / 105 | 8 / 64 | 23 / 61 |
| 16× | 35 / 106 | 1 / 60 | 4 / 62 |
| 32× | 43 / 103 | 0 / 59 | 31 / 86 |
| 64× | 63 / 104 | 17 / 62 | 41 / 104 |
| Across strengths | 323 / 517 | 55 / 307 | 117 / 364 |

The pooled rule lost 210 matches with zero gains. Conditional cuts
gained one and lost 154. The pooled rule produced fewer than 5%
extra reports overall but exceeded that fraction at both extremes.
The conditional rule gave up 48 matches at 4× while preserving all
104 at 64×. Even the two intermediate ratios differed substantially.
The measured primary score depends on motion and gaps as well as
energy. The tables compare frozen policies with different realised
control workloads.

### Bursts shorter than a gap

The bright neighbour was silent for four of 16 segments. We gave the
weak carrier either two or four active segments in that gap and
preserved its total energy. Each entry counts recoveries out of 200
placements across strengths at the workunit midpoint.

| Active interval | Original | Pooled | Conditional |
| --- | ---: | ---: | ---: |
| Central, two segments | 59 | 0 | 59 |
| Central, four segments | 131 | 32 | 103 |
| Initial, two segments | 23 | 0 | 20 |
| Initial, four segments | 82 | 16 | 78 |

The two counts of 59 hide differences. For two-segment central bursts
at 4× the original rule found eight of 40 and the conditional rule
found zero. At 64× they found 14 and 17 respectively. The results
also include initial bursts scored at their own centres. Without a
bright neighbour, all rules recovered 18 of 40 continuous tones and
28 of 40 short central bursts. The ten original workunits produced
no primary reports.

We used the same midpoint frequency and drift tolerances as F50 and
excluded matches in the corresponding target-free controls. The
placements share backgrounds, shapes and controls. These extra reports
measure workload. We do not know how many represent noise, interference
or actual sky signals.

[Individual peaks](../results/mixture-scores.csv) · [Counts by workunit and shape](../results/mixture-summary.csv)
· [Paired gains and losses](../results/impact.csv)

## F60 · Does an extra report match an existing peak?

After F58, we checked why FG04221 alone accounted for 17 of the 35
extra reports at 16×. Before injection the winning peak was at bin
47,451 and −0.12125 Hz/s, with score 50.099. This lay below the primary
threshold of 51.346 but above the original filter 8 report cut of
49.560. A bright injection can trigger a search that now reports
something already present in the original workunit.

We compared each extra report with the original winner, requiring a
half-bin frequency match and drift agreement within 0.01 Hz/s. We also
tried the winner from the next evaluation recording in key order,
wrapping at the end.

| Original rule at 16× | Extra reports | Same recording match | Next recording match |
| --- | ---: | ---: | ---: |
| Bright only, FG04221 | 17 | 17 | 0 |
| Bright only, FG03853 | 6 | 3 | 0 |
| Bright only, all ten | 35 | 20 | 0 |
| Bright and continuous weak carrier, all ten | 128 | 8 | 0 |

Across all five strengths 94 of 323 bright-only extras matched the
original winner. No matches appeared with rotated references. The
same two recordings accounted for every match. Repeated placements
of one peak are not independent detections. The original winner
could itself be a noise fluctuation. This test cannot identify its
physical origin.

Setting aside matching extra reports on both arms changed no continuous
target decisions in this replay. Both original peaks fell outside
the injected frequency range of bins 8,000–24,000. This deliberately
limited test therefore cannot justify rejecting such peaks blindly.
Real observations do not arrive with an uninjected copy. The
[direct follow-up](peak-neighbours.md) measured 164 lost recoveries
near those two peaks. A [second test](gap-bursts.md) traced burst
losses to the earlier step that chooses which peaks to mask.

[Retrospective audit for all three rules](../results/background-audit.csv)

## Reproduce

The [design](uncertainty-protocol.md) preceded F58 at `1b826b6` and
F60 at `87cc2c8`. Use the [FG inputs](fg.md#reproduce) and
[CUDA and FFTW setup](refined-search.md#reproduce). The runs used
Python 3.10.12, NumPy 1.21.5 and an RTX 4060. Allow about 1.14 GiB
for packed inputs in the ignored output directory. The [independent
NumPy checks](../results/mixture-reference.csv) cover a first placement
on each of the 15 recordings. All 90 sampled coarse and fine winners
agreed in rate and bin. Absolute score differences stayed below 0.0004.

```sh
make -f scripts/dual.mk out/refine-search
python3 -m experiments.mixture_inputs
python3 -m experiments.mixture_inputs --verify
out/refine-search mixture
python3 -m experiments.mixture scores > out/mixture-scores.csv
python3 -m experiments.transfer_reference --mixture > out/mixture-reference.csv
cmp out/mixture-scores.csv results/mixture-scores.csv
cmp out/mixture-reference.csv results/mixture-reference.csv
```

The offline steps below use the checked-in scores.

```sh
mkdir -p out
python3 -m experiments.mixture cuts > out/mixture-cuts.csv
python3 -m experiments.mixture summary > out/mixture-summary.csv
python3 -m experiments.background_audit > out/background-audit.csv
for file in mixture-cuts.csv mixture-summary.csv background-audit.csv
do
    cmp "out/$file" "results/$file" || exit 1
done
```
