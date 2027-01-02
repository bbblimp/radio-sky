# What would we lose by excluding a familiar peak?

**Excluding the two recorded peaks removed 164 of 2,116 new
recoveries.** The same exclusion removed zero in the translated
comparison. Repeated peaks deserve a flag. Discarding everything
near them would also discard potentially interesting changes.

## F61 · Compare the original peaks with noise winners

[F60](mixture.md) found the same peaks repeatedly after adding a
bright neighbour to two benchmark recordings. We returned to all
ten unmodified evaluation workunits. For each recorded winner we
removed its measured drift, multiplied the samples by a complex
sinusoid at its frequency and summed them separately in each of
16 segments. We checked those complex amplitudes against a NumPy
FFT. Summed powers agreed with the GPU within 0.001 on all ten.

A search over many bins and drift rates can find an impressive
maximum even on noise. We used **whole-search maxima** from the
[4,096 F33 noise checks](refined-search.md), then regenerated the
signs and verified the powers of the 1,155 winners scoring 46–52.
The shape comparison uses only these similarly strong winners.

| Original | Bin | Drift in Hz/s | Power | Noise maxima ≥ power | Largest segment | Coherent fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| FG03853 | 4,988 | +0.17375 | 48.466 | 284/4,096 | 25.5% | 13.8% |
| FG04221 | 47,451 | −0.12125 | 50.099 | 109/4,096 | 24.8% | 18.0% |

The signed baseband frequencies are +743.27 and −2,694.88 Hz.
Converting to a sky frequency would require the receiver convention.
Both powers fall below our primary cut of 51.346.

For complex segment amplitudes `z` we measured the maximum of
`|sum(z rotated)|² / (16 sum(|z|²))`. We tried phase ramps for
17 offsets from −0.5 to +0.5 bin, holding the within-segment
amplitudes and drift fixed. Among noise winners in the score band,
1,096 and 771 respectively were at least as coherent. The largest
segment was at least as dominant in 203 and 233. These comparisons
are descriptive. The two workunits were picked after F60, and the
reference noise model omits many properties of recorded data.
Neither peak has an identified origin. Reusing the same signs does
not establish an independent repeat.

[Direct sums and segment powers](../results/peak-shapes.csv) ·
[All ten comparisons](../results/peak-summary.csv)

## F62 · Inject on top of the original and next to it

We added either a continuous carrier or a burst in two central
segments. Each signal has energy 128 before quantisation. We
tried nine midpoint offsets (0, ±0.5, ±1, ±2 and ±8 bins), three
drift offsets (0 and ±0.02 Hz/s) and eight phase and magnitude
draws on each workunit. This gives 432 placements per row. A
second set repeats every placement 512 bins higher. One bin is
about 0.149 Hz. The [protocol](revisit-protocol.md) at `286adf1`
defines the two bright neighbours.

The first rule keeps the [F49 shared slot](interruptions.md). The
second removes primary or secondary reports within half a bin and
0.01 Hz/s of the measured original peak. That knowledge is
available in this experiment. A real search does not have a clean
copy guaranteed free of the target. Hits need both the same
frequency and drift tolerances around the injection. If either
policy already matches on its target-free control we exclude that
placement from both hit counts and retain it in the denominator.

| Bright neighbour | Weak target | Control matches | Before | After exclusion | Lost |
| --- | --- | ---: | ---: | ---: | ---: |
| None | Continuous | 0 | 361 | 320 | 41 |
| None | Burst | 0 | 358 | 322 | 36 |
| Distant | Continuous | 21 | 349 | 322 | 27 |
| Distant | Burst | 21 | 336 | 317 | 19 |
| Parallel, eight bins away | Continuous | 22 | 361 | 336 | 25 |
| Parallel, eight bins away | Burst | 22 | 351 | 335 | 16 |

Of 2,592 placements near the peaks, 86 had a control match. All
164 losses were at unchanged drift, 69 directly on the peak and
95 half a bin away. FG03853 lost 94 and FG04221 lost 70. The
offsets and draws share **two** original recordings. At exact
coincidence a new above-cut report shows a change in detectability.
It cannot resolve two distinct physical sources at that location.

The distant arm reused 16 distinct bright-only controls across
positions and durations. Its seven extra reports all disappeared
under the veto. The parallel arm used 432 controls near the peaks
and 432 in the translated region, with 78 and 87 extras respectively
before exclusion, then 21 and 18. Counts across durations share
those controls. The recorded region can produce extra reports even
when the injected pair lies elsewhere.

[Individual scores](../results/nearby-scores.csv) ·
[All offsets, draws and controls](../results/nearby-summary.csv) ·
[Independent peak checks](../results/nearby-reference.csv)

## F63 · Can the two measured tracks identify duplicates?

We divided the secondary score by four if the measured lines
stayed within 12 bins of one another throughout the middle half of
the workunit. This requires only their measured drift and circular
frequency separation. We repeated [F58 pooled calibration](mixture.md)
on 840 controls. The [cuts](../results/duplicate-cuts.csv) stayed
at 72.734 and 124.718 for 21 plus 21 calibration reports.

On steep crossings the penalty preserved 307 of 1,400 continuous
recoveries and all 48 baseline burst recoveries across 800 placements.
It reduced the 55 extra reports on 1,400 controls to 51. On the
parallel trials above, pooled reporting found 615 continuous
targets and 684 bursts out of 864 each across both regions. The
penalty lost **all 1,299**. Both rules gave zero extras on the same
864 parallel controls. The distant trials kept all their recoveries.

These are different thresholds from F62. The numbers demonstrate
why judging a rule on crossing tracks alone is unsafe. The
[spacing and gap tests](gap-bursts.md) follow up on eight other
recordings and test a change to the earlier masking step.

[Crossing comparisons](../results/duplicate-summary.csv) ·
[Parallel and distant comparisons](../results/nearby-summary.csv)

## Reproduce

With checked-in summaries and scores the tests are offline.

```sh
mkdir -p out
python3 -m experiments.peak_shapes > out/peak-summary.csv
python3 -m experiments.nearby cuts > out/duplicate-cuts.csv
python3 -m experiments.nearby mixture > out/duplicate-summary.csv
python3 -m experiments.nearby nearby > out/nearby-summary.csv
for f in peak-summary duplicate-cuts duplicate-summary nearby-summary
do
    cmp results/"$f".csv out/"$f".csv
done
python3 -m unittest tests.findings.test_f61_shapes tests.findings.test_f62_exclusion tests.findings.test_f63_duplicates
```

Full replay uses the [FG inputs](fg.md#reproduce) and
[F33 GPU build and noise winners](refined-search.md#reproduce).
The F61 generator checks every noise score against the stored table.

```sh
make -f scripts/dual.mk out/refine-search
out/refine-search noise
python3 -m experiments.peak_shapes --measure > out/peak-shapes.csv
python3 -m experiments.nearby_inputs
python3 -m experiments.nearby_inputs --verify
out/refine-search nearby
python3 -m experiments.nearby scores > out/nearby-scores.csv
python3 -m experiments.transfer_reference --nearby > out/nearby-reference.csv
for f in peak-shapes nearby-scores nearby-reference
do
    cmp results/"$f".csv out/"$f".csv
done
```
