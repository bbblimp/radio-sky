# Can a finer drift search recover weak signals at a measured alarm rate?

**At the strongest injection, refinement recovered 115 of 120 targets,
up from 67.** At intermediate strength we saw 62 recoveries, up from 35.
A brighter stationary neighbour reduced both searches to zero. Keeping
a second, separated candidate restored 62 recoveries in that test.

## F32 · Run the fine search on the GPU

The [earlier implementation](drift.md) tried 21 drift rates on the GPU
and refined them in a separate NumPy experiment. The [new implementation](../client/refine-search.cu)
keeps the input, coarse selection, phase corrections, transforms and
second selection on the device. Both implementations save the best
coarse and refined peak. The two passes search for one signal.

We retain the F28 grid of ±0.20 Hz/s in 0.02 Hz/s steps, then search
within ±0.02 Hz/s of the best rate at 0.00125 Hz/s spacing. The second
batch always computes 32 corrections and discards rates outside the
original range. Both stages sum powers from 16 consecutive 65,536-point
transforms. The device holds about 848 MiB of phase tables and working
spectra plus FFT workspace. The CPU and GPU use the same coefficients.

| Warm two-stage search | Median per workunit | Range of batch medians |
| --- | ---: | ---: |
| Six FFTW threads, Ryzen 5 7600 | 62.19 ms | 60.30–64.34 ms |
| CUDA and cuFFT, RTX 4060 | 14.03 ms | 14.02–14.04 ms |

The GPU took about a quarter of the CPU time, a **4.43× speedup**
on this run. We used the [same desktop/toolchain as F21](dual-search.md).
Each median covers 52 F28 inputs, one warm-up then five repetitions per
input. Timing includes sign conversion, GPU transfers of the input and
the two peaks, and both decisions. It excludes file I/O, reusable plans,
phase table construction and upload, and F36's optional second search.
An earlier run gave 62.79 and 14.03 ms. A repeat during other CPU work
gave 73.33 and 14.05 ms. The table records the final isolated run.

[All 52 inputs](../results/refinement-parity.csv) matched double-precision
NumPy on winning bins, rates and localisation decisions in both stages.
The largest absolute differences in normalised summed power were below
0.000104. This is a single-resolution, standalone experiment. We have
not modified the production BOINC client or timed a complete v8 search.

## F33 · What happens to false alarms?

The [design](validation-protocol.md) at `791170f` sets the calibration
budget to 41 alerts in 4,096 synthetic workunits. Each consists of
1,048,576 independent complex sign pairs. We set each threshold to the
42nd largest score and require a strict exceedance. We then applied
the same thresholds to a second 4,096 workunits from a different seed.

| Search | Cut | Training alerts | Independent alerts | Check fraction and 95% interval |
| --- | ---: | ---: | ---: | ---: |
| Coarse | 49.78762 | 41 | 40 | 0.98% (0.72–1.33%) |
| Refined at coarse cut | 49.78762 | 146 | 130 | 3.17% (2.68–3.76%) |
| Refined at its own cut | 51.34578 | 41 | 51 | 1.25% (0.95–1.63%) |

Separate calibration brought the rate closer to the 1% target. It did
not produce identical counts on unseen noise. The Wilson intervals are
pointwise, conditional on the chosen cuts and independent sign model.
They exclude threshold-estimation uncertainty and telescope interference.
The two searches use the same checks. At their own cuts, 17 triggers
coincided, 23 were coarse only and 34 were refined only.

[Noise maxima](../results/drift-noise.csv) · [Cuts and intervals](../results/drift-cuts.csv).
A check here concerns one maximum over a workunit. These counts do not
measure a false-alarm rate per observing campaign.

### How much of the gain survived on recorded backgrounds?

All 15 [FG recordings](fg.md) were new to this drift test. Earlier
experiments used them for other questions. None of the 15 unmodified
workunits triggered either method. That is too small a sample to measure
a rare background rate. All 15 controls containing an added stationary
interferer triggered, as expected for a strong real signal in the samples.

We used eight new placements per stream with continuous midpoint
frequencies and rates. The same placement recurs across energies.
We restored magnitudes conditional on the recorded signs and requantised
after injection. Each method had one candidate. A success required the
winner within half a frequency bin and 0.01 Hz/s, above its own threshold
and without a coincident control match.

| Input energy before quantisation | Coarse | Refined | Gained | Lost |
| --- | ---: | ---: | ---: | ---: |
| 64 | 12/120 | 20/120 | 8 | 0 |
| 128 | 35/120 | 62/120 | 28 | 1 |
| 512 | 67/120 | 115/120 | 50 | 2 |
| 128 plus stationary neighbour of energy 256 | 0/120 | 0/120 | 0 | 0 |

Without thresholding, the first three coarse counts were 16, 40 and
67 and the refined counts were 25, 63 and 115. The three losses with
thresholds involved midpoint estimates just outside the accepted bin.
In every crowded case the stronger signal at bin 30,000 won.
[Inputs and peak scores](../results/drift-fg.csv) include failed cases.

## F36 · Look for another candidate

We specified the [follow-up](validation-protocol.md) in `30ade50`
after seeing the crowded results. Keep the primary winner if it clears
the refined cut. Only then run both stages again while excluding bins
within 160 bins of the primary midpoint, with circular distance. Keep
a second winner if it clears the same cut. The exclusion is about
23.84 Hz to either side and covers the midpoint-to-end displacement
under the largest relative drift in the trial range.

On the earlier 120 crowded inputs this recovered **62 targets** from
65 additional reports. The 15 stationary-only controls produced no
extra reports. Among the independent synthetic checks, 51 workunits
still triggered and two acquired an extra report, giving 53 reports.
The trigger count is unchanged by construction. A second pass increases
review and compute costs on inputs with a primary alert.

### A new neighbour test with two drifting signals

Each of four fresh placements on each FG stream has one brighter-only
control and three separations. The strong and weak energies are 256 and
128. Both rates vary independently. The exclusion is centred on the
estimated winner, so the brighter signal need not always win.

| Initial midpoint separation | Primary only | With extra candidate | Extra reports |
| --- | ---: | ---: | ---: |
| 80 bins (11.92 Hz) | 10/60 | 10/60 | 1 |
| 160 bins (23.84 Hz) | 12/60 | 12/60 | 11 |
| 800 bins (119.21 Hz) | 10/60 | 32/60 | 32 |

At 800 bins the second search gained 22 and lost zero. At and inside
the nominal boundary it gained no correct matches. One of 60 brighter-only
controls acquired an extra report. None matched a target by coincidence.
One fixed exclusion trades a blind spot near a source for coverage
farther away. The [follow-up](tracking.md) tests exclusions based on
the estimated sweep and the location in each time segment, including
cases where the two signals cross.

[Per-placement scores](../results/neighbour-scores.csv) include every
recorded-background trial and the 51 triggered noise checks. Use the full
4,096-row check subset of the noise table for the denominator. All primary
peaks on previously scored inputs were rechecked against their saved bins,
rates and scores before summarising. The paired designs reuse backgrounds
and do not support an archive-wide loss estimate.

## Reproduce

Prepare the [FG inputs](fg.md#reproduce), [FFTW sysroot](client.md) and
[CUDA tools](dual-search.md#reproduce). Fixture preparation uses about
1.6 GiB under `out/refine`. Compile for your GPU using `SM` and
`CUDA_HOME` if needed. The commands below write a fresh comparison to
`out`. The scoring tools use the published noise table for later stages,
so verify it before using them.

```sh
make -f scripts/dual.mk out/refine-search
python3 -m experiments.refinement_inputs
out/refine-search parity
python3 -m experiments.refinement_scores parity > out/refinement-parity.csv
out/refine-search noise
python3 -m experiments.refinement_scores noise > out/drift-noise.csv
cmp out/drift-noise.csv results/drift-noise.csv
python3 -m experiments.refinement_scores cuts > out/drift-cuts.csv
out/refine-search fg
python3 -m experiments.refinement_scores fg > out/drift-fg.csv
python3 -m experiments.neighbours
out/refine-search backup
python3 -m experiments.neighbour_scores > out/neighbour-scores.csv
python3 -m unittest tests.findings.test_f32_gpu tests.findings.test_f33_thresholds tests.findings.test_f36_neighbours
```

Expect timing variation. Different FFT implementations may also change
floating-point scores. For a different device, recompute thresholds from
its training scores and evaluate them in a separate checkout. Keep the
reference tables for comparison.
