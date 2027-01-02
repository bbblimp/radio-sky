# Research plan

Start with the [phase review after F74](checkpoint.md). It proposes
a stopping point and one bounded validation option. The ideas below
remain available for future phases. See [Doppler and sky motion](motion.md)
for what the existing recordings can tell us about a moving source.

## Evidence required for each finding

Use the [finding register](findings.md) to link one independently runnable
check to the evidence, comparison population and remaining uncertainty.
Measure both gains and losses on the same inputs. Follow the [sampling
plan](impact.md) before estimating a survey-wide effect.

The [standalone v8 experiment](lab.md) tests improvements to reporting.
The [pulsar and repeat-visit study](clock.md) tests when timing or another
observation might recover a target. The [compute plan](compute.md)
compares a native baseline with Rust, CUDA and OpenACC options.

## Parkes

[Five matched archive observations](p595.md) now test the classroom time and frequency scales.

[Initial result](vela.md) — two observations compared in phase and time. The apparent dispersion measure awaits a processing-history check.

**First observation.** Can we independently estimate a known pulsar's
dispersion measure from a small public observation of Murriyang, the CSIRO
Parkes radio telescope? A frequency-dependent arrival delay offers a useful
test of detecting a pattern spread over several channels.

1. Select a high signal-to-noise observation from the [PULSE@Parkes student
   database](https://research.csiro.au/pulseatparkes/database/). Start with
   its eight-channel text product. Record the observation ID, channel centres,
   time or phase scale, folding period and any applied dispersion correction.
   Confirm that delays remain measurable. If the profiles were already aligned,
   recover only a residual or choose another product.
2. Choose a high-frequency reference profile. Estimate lags by cross-correlation
   with each other channel. Check for whole-period ambiguity and fit lag against
   the difference in inverse squared frequencies. Inspect fit residuals, vary
   the reference channel and repeat after omitting each channel in turn.
3. Freeze the result before comparing with the [ATNF Pulsar
   Catalogue](https://www.atnf.csiro.au/research/pulsar/psrcat/). Report the
   uncertainty, epoch and any correction already applied. Shuffle channel
   labels as a negative control and repeat on a second observation.
4. For finer resolution inspect [CSIRO's P595 products and format
   notes](https://research.csiro.au/pulseatparkes/data-analysis/). Credit
   the observers and follow [CSIRO's citation guidance](https://research.csiro.au/pulseatparkes/professionals/).
   Folded profiles cannot recover individual events or the original electric field.

Extensions include measuring pulse morphology across frequency, testing for
variability across epochs and examining unusual transients in suitable
time-resolved data. Before proposing a new source, check catalogues, instrumental
artefacts, terrestrial interference, independent detections and sky localisation.
Preserve inconclusive cases with their limitations.

## SETI@home audit

[Client replays](client.md) and [controlled injections](injection.md)
established the first selection effect. The [recorded-background tests](fields.md)
separate losses in peak finding, early stopping and downstream counts.
See the [Voyager sample-length audit](voyager-tail.md) for a separate
reproducibility issue.

[Initial source comparison](report-limits.md) — four pre-write guards checked in a historical copy. See the [official snapshot and Voyager comparison](voyager.md) for the later behaviour.

Read the [front-end paper](https://arxiv.org/html/2506.14718v1) alongside the
[client and simulator](https://sourceforge.net/projects/seti-boinc/), and the
[findings paper](https://arxiv.org/html/2506.14737v1) alongside
[Nebula](https://sourceforge.net/projects/seti-science/). Pin versions and match
each to a specific observing period. The publications describe an archive at
NERSC. Access to raw Arecibo recordings remains unverified. Where needed, seek
a documented baseband example from [Breakthrough Listen](https://breakthroughinitiatives.org/opendatasearch).

| Audit item | Reproducible check |
| --- | --- |
| Time and frequency seams | Sweep event phase and subband offset through the splitter. Include both filter generations. |
| Early termination | Distinguish the server spike limit of eight from the client total cap of 30 in the tested snapshot. Compare default and completed runs under interference. |
| Numerical fidelity and speed | Compare scores near thresholds with a reference implementation. Record hardware, precision, elapsed time and peak memory. |
| RFI rejection | Trace labelled injections from the input through candidate ranking. Count where and why each is lost. |
| Information discarded | Compare raw samples, channel powers and detection lists. Record which tests become impossible at each step. |

Keep documented design trade-offs separate from verified implementation bugs.
Require a minimal reproducer for any claimed defect.

The [FG follow-up](fg.md) tests new recording dates, close neighbours
and missed [pulse windows](pulse-window.md). The [modulation tests](modulation.md)
now cover equal-energy tones, sinusoidal FM, three carriers, off-grid
frequencies and mismatched patterns on Gaussian and sign-quantised data.

## Signals worth testing

- **Astrophysics.** Include dispersed pulses, periodic trains, variable sources,
  scintillation and known terrestrial or instrumental lookalikes.
- **Virtual Earth.** Simulate a beacon, FM, frequency shifts, bursts and multiple
  carriers with common timing. Ask which remain observable as received power
  falls. Compare at fixed received energy and report bandwidth and duty cycle.
- **Dark Forest scenario.** A civilisation might minimise observable emissions.
  Treat this as a selection effect. Vary the chance that a narrow beam crosses
  the receiver, burst timing relative to observation gaps and leakage power.
  Separately estimate the chance of observing any emission and the chance of
  detecting it given that it was recorded. A null result cannot establish intent
  or distinguish perfect silence from absence.
- **Motion and clocks.** Test a constant fractional shift separately from changing
  drift, orbital curvature and a common time scaling across carriers. A constant
  gravitational shift is degenerate with unknown transmitted frequency. Use
  known simulated trajectories to test time corrections, including receiver motion.

Start with Fourier power, drift correction and autocorrelation as baselines.
Compare cross-channel timing, cyclostationarity, chirplets and wavelets on the
same inputs. Evaluate machine learning on entire held-out observing sessions
to avoid leakage between overlapping windows. Include controls with no injections
and realistic interference. Calibrate each method on separate data, accounting
for all searched templates. Report recovery curves with uncertainty at the same
false alarms per observing hour, along with computing cost and failure cases.

## When to ask for feedback

Prepare a one-page result for Parkes/CSIRO after reproducing a known measurement
and one controlled comparison. Include an observation ID, rerun command, a plot
with uncertainties, a failed case and one precise question about interpretation
or instrumentation. No outreach is scheduled.

For a future CSIRO or SKA observing proposal, identify one measured limitation
that existing data cannot resolve. Quantify the effect of changing bandwidth,
sampling, integration, polarisation, beam coverage or observing cadence.
Estimate the data volume and state which observation would decide the question.
A small ground-based receiver could provide a local interference comparison.
