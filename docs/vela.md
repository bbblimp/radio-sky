# A quarter turn across eight channels

**Question.** Does a pattern measured in one Vela observation recur in a second
one, even when the pulse falls at a different place in the folded profile?

We found a repeatable shift in two public PULSE@Parkes files for PSR J0835−4510.
Channel 0 lags channel 7 by **0.252947 and 0.252782 rotations** on the nearest
phase branch. In December the reference pulse peaks at bin 21. In September it
peaks at 703. Measuring the *difference* within each file lets us compare them
without having to align their starting phases.

![December pulse lag by channel and September minus December differences](../results/vela.svg)

| Channel | December lag (bins) | September lag (bins) |
| ---: | ---: | ---: |
| 0 | 259.018 | 258.849 |
| 1 | 217.991 | 217.919 |
| 2 | 178.600 | 178.713 |
| 3 | 140.410 | 140.605 |
| 4 | 103.450 | 103.676 |
| 5 | 67.766 | 67.960 |
| 6 | 33.291 | 33.329 |
| 7 | 0 | 0 |

## What the numbers mean

The telescope data have been folded, combining many rotations into one
profile per channel. Each profile has 1,024 phase bins. We subtract each
mean, normalise to unit length and compute a circular cross-correlation with
channel 7 using Fourier transforms. A three-point parabola around the maximum
estimates a fractional bin. Positive lag means later in the stored profile.
We report the closest shift, so whole rotations remain ambiguous.

- **Repeatability.** The RMS difference across all eight lags, including the
  fixed zero, was 0.1480 bins. A straight line fitted to December lag versus
  channel index predicted September with 2.7787 bins RMS error. The small
  departures from a straight line repeat too.
- **Reference check.** Using channel 6, then expressing all differences
  relative to 7 again, changed any result by at most 0.0064 bins.
- **Channel order.** Of the 5,040 assignments of the other seven September
  channels, only the original order matched December this closely. This is
  an order check. The channels share processing and are not exchangeable
  independent observations. No discovery significance is implied.
- **Uncertainty.** Both observations were inspected before selecting the
  comparison. The spread between two files is descriptive. Interpolation
  precision alone cannot supply physical error bars. Profile evolution, shared
  processing and a common reference can shift several lags together.

## Why we stopped short of a dispersion measure

A cold plasma delays lower frequencies more strongly. A physical measurement
requires actual channel centres, the folding period and the dispersion
corrections already applied or reversed when making the classroom files.
The text headers contain none of these. The [receiver's full operating
range](https://research.csiro.au/pulseatparkes/professionals/) does not
establish the frequencies of this particular eight-channel product.
Processing could impose some or all of this sweep.

**Next test.** Match the files to P595 observations by source and acquisition
time. Verify frequency order, time units, folding ephemeris and processing
history against the original metadata and the classroom conversion. Check
for phase wraps. Fit delays against inverse frequency squared only after those
checks. Estimate uncertainty from separate subintegrations, reserve a fresh
epoch for validation and compare with the [ATNF catalogue](https://www.atnf.csiro.au/research/pulsar/psrcat/).

## Reproduction and provenance

Run from the root with NumPy installed. Omit `--download` to use local files.

```sh
python3 -m experiments.vela --download --plot results/vela.svg
```

Inputs retrieved 2026-12-29 from [PULSE@Parkes](https://research.csiro.au/pulseatparkes/data-analysis/),
CSIRO's Murriyang telescope on Wiradjuri Country. The labels use the filename
dates, which can differ from school session dates. See [Hobbs et al. (2009)](https://arxiv.org/abs/0907.4847).

| File | Source record |
| --- | --- |
| [uwl_261210_221035_b2.rf](https://pulseatparkes.atnf.csiro.au/data_display/uwl_261210_221035_b2.rf.8channels.txt) | [SA Summer Vacation Students](https://pulseatparkes.atnf.csiro.au/pulsarSchoolShow.php?id=279&psr=J0835-4510) |
| [uwl_260918_022658_b2.rf](https://pulseatparkes.atnf.csiro.au/data_display/uwl_260918_022658_b2.rf.8channels.txt) | [Vela observation list](https://pulseatparkes.atnf.csiro.au/pulsarShow.php?psr=J0835-4510) |

The first run used the numeric rows retrieved through a web reader. The
[script](../experiments/vela.py) pins SHA-256 digests of the 8,192 ordered
rows per file after whitespace normalisation. Each row contains subintegration,
channel, bin and profile value. The header and original file formatting are
outside the digest. Downloads stay local. The published figure uses derived
lags only. Tested with Python 3.10.12 and NumPy 1.21.5.
