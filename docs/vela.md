# A quarter turn across eight channels

[Follow-up](p595.md) — five matched archive observations now test the time and frequency axes.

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

## From phase lag to an apparent dispersion measure

The text files omit frequency and time calibration. We retrieved the
[December](https://pulseatparkes.atnf.csiro.au/pulsardistance/measureTimes.php?psr=J0835-4510.uwl_261210_221035_b2.rf)
and [September](https://pulseatparkes.atnf.csiro.au/pulsardistance/measureTimes.php?psr=J0835-4510.uwl_260918_022658_b2.rf)
classroom charts separately. Their generic introductory text gives different
frequencies from the observation-specific charts. We used the chart axes
after exactly matching all 8,192 first-cycle values per file to the text data.

The labelled centres run from 1,348 to 1,460 MHz in 16 MHz steps. The
displayed interval is 87.234375 microseconds per bin, or 89.328 ms per cycle.
We used the nearest phase branch, without adding any whole rotations.
A cold plasma delays lower frequencies more strongly. With frequencies in MHz,
fit a free offset and the slope DM in pc cm⁻³ by unweighted least squares.

```text
delay_seconds = offset + DM × 4148.808 × (frequency⁻² − 1460⁻²)
```

| File | Outer lag (ms) | Apparent DM | RMS residual (bins) | DM omitting one channel at a time |
| --- | ---: | ---: | ---: | ---: |
| December | 22.5952 | 67.0817 | 0.0459 | 67.0767–67.0929 |
| September | 22.5805 | 67.0353 | 0.1394 | 67.0050–67.0738 |

The textbook curve fits the displayed sweep well. The drop-one ranges
measure sensitivity to channel selection, not confidence intervals. A common
reference affects all lags. The free intercept absorbs its common time shift.

**Catalogue check.** After fitting, we looked up J0835−4510 in the
[ATNF Pulsar Catalogue](https://www.atnf.csiro.au/research/pulsar/psrcat/)
v2.9.0. The entry gives 67.771 pc cm⁻³ at MJD 58645.5 (sjd+21). Both fits
are about 1% lower. The epochs differ and the conversion history of these
teaching products remains unverified. We cannot attribute the difference
to a change in interstellar plasma. In particular, a processing step could
have removed or restored a model delay. The estimated DM describes the
displayed data. Independent astrophysical confirmation remains open.

**Next test.** Match the files to the original P595 metadata. Verify folding,
channel averaging, dedispersion and any reapplication of delay. Estimate
uncertainty using separate subintegrations and reserve a fresh epoch for
validation. The [ATNF archive](https://www.atnf.csiro.au/research/pulsar/psrcat/downloads/psrcat_pkg.tar.gz)
used on 2026-12-29 had SHA-256
`55daa29f71f344c8de4064969b5812d6cb3a9b851efae0bef004ac9d5f6740c0`.
For the dispersion convention see [Lorimer & Kramer as summarised here, §2](https://pure.manchester.ac.uk/ws/portalfiles/portal/173354595/FULL_TEXT.PDF#page=28).

## Reproduction and provenance

Run from the root with NumPy installed. Omit `--download` to use local files.

```sh
python3 -m experiments.vela --download --plot results/vela.svg
python3 -m experiments.dispersion --download
```

Inputs retrieved 2026-12-29 from [PULSE@Parkes](https://research.csiro.au/pulseatparkes/data-analysis/),
CSIRO's Murriyang telescope on Wiradjuri Country. The labels use the filename
dates, which can differ from school session dates. See [Hobbs et al. (2009)](https://arxiv.org/abs/0907.4847).

| File | Source record |
| --- | --- |
| [uwl_261210_221035_b2.rf](https://pulseatparkes.atnf.csiro.au/data_display/uwl_261210_221035_b2.rf.8channels.txt) | [SA Summer Vacation Students](https://pulseatparkes.atnf.csiro.au/pulsarSchoolShow.php?id=279&psr=J0835-4510) |
| [uwl_260918_022658_b2.rf](https://pulseatparkes.atnf.csiro.au/data_display/uwl_260918_022658_b2.rf.8channels.txt) | [Vela observation list](https://pulseatparkes.atnf.csiro.au/pulsarShow.php?psr=J0835-4510) |

The first run used the numeric rows retrieved through a web reader. Both files were then verified against direct CSIRO downloads. The
[script](../experiments/vela.py) pins SHA-256 digests of the 8,192 ordered
rows per file after whitespace normalisation. Each row contains subintegration,
channel, bin and profile value. The header and original file formatting are
outside the digest. Downloads stay local. The published figure uses derived
lags only. Tested with Python 3.10.12 and NumPy 1.21.5.
