# When the drift falls between search trials

**Refining around the strongest trial raised correct localisations from
17 to 31 out of 32 new placements.** The strongest peak on every
unmodified recording also rose. Better localisation of an injected
signal leaves a separate problem of setting an alert threshold.

## F27 · Check the same search on CPU and GPU

We used four [PG workunits](fields.md) at 9,765.625 complex samples/s.
Each provided one control and four new injections. For each of 21 trial
rates from −0.20 to +0.20 Hz/s at 0.02 Hz/s spacing we removed a linear
drift by multiplying by exp(−iπrt²), where t is relative to the midpoint.
We transformed sixteen consecutive groups of 65,536 samples and summed
their normalised powers by bin. The largest sum identifies a frequency
and a drift. We searched every bin, with no target coordinates available
to the detector.

| Tone drift | Correct midpoint bin and rate | Result |
| --- | ---: | --- |
| 0 Hz/s | 4/4 | Exact |
| +0.06 Hz/s | 4/4 | Exact |
| −0.16 Hz/s | 4/4 | Exact |
| +0.07 Hz/s | 0/4 | Adjacent trial rate, one to three bins away |

All signals were centred on a frequency bin and had total energy 512
before requantisation. A correct result had to fall within half a bin
and 0.01 Hz/s. We chose the strongest peak without an alert threshold.
The [420 per-rate peaks](../results/drift-search.csv) agreed on bin
between NumPy double precision, FFTW and CUDA single precision, including
the controls. All 20 winning rates agreed. Maximum absolute differences
in summed power relative to NumPy were 0.000098 or less for FFTW and
0.000104 or less for CUDA.

### Desktop timing

| Warm search per workunit | Median | Range of batch medians |
| --- | ---: | ---: |
| Six CPU threads, Ryzen 5 7600 | 24.307 ms | 21.899–31.250 ms |
| RTX 4060 | 5.272 ms | 5.265–5.283 ms |

The ratio of medians was **4.61**. We took one warm-up followed by five
CPU and eleven GPU measurements per input, then the median of the 20
medians. Each time appears on all 21 trial rows of its batch. The
[implementation](../client/drift-search.cu) times sign conversion, phase
correction, 336 transforms, power summation, peak selection and both
GPU transfers (2 MiB of input and 21 peaks of output). It excludes
fixture preparation, file I/O, allocation, plans, the reusable 168 MiB
rotation table and its initial upload. The device also stores 168 MiB of
working data plus FFT workspace. Both paths share identical single
precision coefficients. The [NumPy reference](../experiments/drift_search.py)
generates its own double precision coefficients.

This is a standalone, single-resolution search on the [F21 desktop](dual-search.md).
It does not time the full v8 pipeline, compare energy use or establish
speed on different machines. The v8 search has its own drift schedule.

## F28 · A smaller step near the winner

A 65,536-sample FFT here resolves about 0.149 Hz. A 0.01 Hz/s residual
can move the frequency about 1.07 Hz over 107.37 seconds, or 7.2 bins.
Power summed at a fixed frequency can spread across several bins.

We specified a [two-stage search](persistence-protocol.md) at `2a202ae`
after seeing the F27 misses. Recheck the winning rate within ±0.02 Hz/s
in steps of 0.00125 Hz/s and keep the strongest peak. At most 53 trial
rates are needed, compared with 321 to cover the entire interval at
that spacing. A wrong coarse winner can still send refinement to the
wrong neighbourhood. This stage ran in NumPy only.

- On the original 16 injections, the 12 exact hits remained and all four
  halfway cases were recovered. These examples motivated the method.
- For the separate 32 placements, each PG recording contributed eight
  continuous random rates and midpoint frequencies. The coarse pass
  succeeded 17 times. Refinement gained 14 and lost zero. No unmodified
  control matched either method at those coordinates. The remaining
  failure, PG0444 placement 4, missed by 0.5202 bin. We kept the
  half-bin boundary fixed.
- The four controls changed winning bin in every case. The largest
  control score increased from 45.44 to 47.65. Any threshold based on
  the coarse trials needs recalibration before scientific use.

[All placements, controls and misses](../results/refine-drift.csv) ·
[Paired counts](../results/impact.csv). The 32 challenges reuse four
backgrounds. No historical sensitivity or discovery rate follows.

## F25 · A slow drift can also be filtered downstream

A separate check follows actual v8 reports. The [published back-end
method, §VI.4.1](https://arxiv.org/html/2506.14737v1) flags spikes and
Gaussians when both the DFT length exceeds 32,768 and the absolute
topocentric drift is below 0.086 Hz/s. Our [replay](../experiments/drift_filter.py)
uses the reported `chirp_rate` for this check. The published thresholds
are strict. We do not apply this v8 report rule to the new F27 detector.

In the pinned [v8 source](client.md) the assimilator's
`sah_assimilate_handler.cpp` lines 371–385 apply type limits before
preprocessing and inserting records. Lines 464–480 call an optional
interference check. That source alone does not establish which later
filters ran on a particular workunit. We applied only the published drift
criterion offline, with no emulation of the other time, sky, frequency
or ranking decisions.

| [Earlier paired trials](overlap.md) | Matching reports before | After | Targets before | After |
| --- | ---: | ---: | ---: | ---: |
| FG completed search | 20,514 | 11,252 | 15 | 15 |
| PG completed search | 8,033 | 4,605 | 12 | 12 |
| FG spread after counts | 13 | 13 | 12 | 12 |
| PG spread after counts | 8 | 8 | 7 | 7 |

The filter removed **12,690 of 28,547 matching reports** in the completed
searches. All 27 targets still had a match. None of the matched reports
after spread, alternating grids or merged selection was lost. All controls
were clear at the tested tracks. This is a useful example of why counting
reports alone can give a misleading estimate of missed sources.

These specific [108 comparisons](../results/drift-filter.csv) used the
new F20 and F22 pairs at primary origin zero. Targets drifted at ±0.058
Hz/s in a deliberately narrow ±0.08 Hz/s search. The test favours
exposure to this rule and cannot estimate its prevalence in the archive.

## Reproduce

F25 requires [the saved overlap runs](overlap.md#reproduce). F27 uses
the [pinned sources and FFTW sysroot](client.md), CUDA 12.6, GCC 11.4
and the desktop configuration in [F21](dual-search.md). Override
`CUDA_HOME` and `SM` on the make command for a different installation.
F28 uses the pinned PG inputs, NumPy and the checked-in F27 table.
Raw timings will vary. All output files below stay local.

```sh
python3 -m experiments.drift_filter > out/drift-filter.csv
cmp out/drift-filter.csv results/drift-filter.csv

python3 -m experiments.drift_search --export
make -f scripts/dual.mk out/drift-search
out/drift-search > out/drift/native.csv
python3 -m experiments.drift_search > out/drift-search.csv
python3 -m experiments.refine_drift > out/refine-drift.csv
cmp out/refine-drift.csv results/refine-drift.csv
python3 -m unittest tests.findings.test_f25_filter tests.findings.test_f27_drift tests.findings.test_f28_refine
```
