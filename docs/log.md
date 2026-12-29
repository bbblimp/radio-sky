# Project log

## 2026-12-29 · Establish the baseline

**Motivation.** A former SETI@home volunteer asked whether modern methods could
make more of existing recordings. We broadened the project to include natural
radio sources, independent checks of known objects and experiments with our
own instruments. The [research plan](research.md) records the hypotheses.

| Work completed | What it establishes | Open question |
| --- | --- | --- |
| [Time overlap](time-overlap.md) | A 60 s event fits entirely inside one window for 54.2% of start phases under the published geometry. | Does splitting alter sensitivity at a fixed false-alarm rate? |
| [Parkes profiles](vela.md) | Two Vela lag curves agree within 0.148 bins RMS. | How much of the curve was imposed during file preparation? |
| [Reporting limits](report-limits.md) | One 2012 copy uses two different equality checks. | Which deployed versions, if any, behave differently at runtime? |

**Follow-up.** Retrieved the classroom chart axes, matched the sample values
and fitted [apparent dispersion measures](vela.md) of 67.08 and 67.04 pc cm⁻³.
Pinned the official 2025 source and [compared two Voyager result files](voyager.md).
The historical equality difference is absent in these five official reporters.
The client and server apply different limits. These observations narrow the
audit to version history, processing order and downstream selection.

**Decisions.** Work with small public samples before seeking access to the
Arecibo archive. Use simulations with known truth before ranking anomalies.
Keep external source and telescope data out of Git. SkyView remains a feasibility
study. We have not contacted an observatory.

## 2026-12-29 · From source review to controlled tests

- [Built the CPU client](client.md) from a pinned upstream snapshot. Reproduced
  all 30 Voyager detections byte for byte. At 10,000 records only 23 showed
  small numerical differences. Completed the separate 22-detection
  reference workunit after a checkpoint restart. Two much larger Voyager
  experiments hit their time budgets and are excluded from the comparison.
- [Ran 88 synthetic workunits](injection.md) in matched pairs. The weak
  tone disappeared from every capped two-tone result. We tried frequency
  grouping, recorded where 100 Hz failed and selected 10 Hz for further
  evaluation. The [48 follow-up workunits](offsets.md) use 16 new frequencies.
  Small output and low computation cost are separate goals. Our selector
  still needs the longer search.
- [Measured boundary losses](seams.md) with and without advance knowledge
  of the event timing. Joining the overlap once helped most for the
  evenly split 60 s tone. Results concern a simplified detector.
- [Matched five Vela dates](p595.md) to CSIRO P595 files. The archive
  timing and a trial +4 MHz shift in classroom centres explain most of
  the apparent DM gap. Background correlations support the middle six
  December groups. Cross-date controls also show structure, so we subtracted
  their mean and repeated the test with a wider pulse mask. The exact
  conversion is still unknown. The [question for Parkes](parkes-question.md)
  is a draft. No message has been sent.

These experiments used Python 3.10, NumPy 1.21.5 and, for PSRFITS, Astropy
5.3.4. The [build notes](client.md) identify the compiler and libraries.
Small derived tables and plots are under `results/`. Raw inputs, external
source trees, checkpoints and client output stay local.

### Next work, in order

1. Find several independent real backgrounds with documented provenance.
   Add crowded bands, moving interferers and intermittent signals. Compare
   first-30 reporting with frequency diversity at equal output size.
   Record compute time, memory and false alarms per observing hour.
2. Sweep the subband boundary and add timing gaps, off-grid frequencies
   and phase uncertainty to the two-window search. Compare fixed-energy
   bursts, FM and multiple carriers with shared timing.
3. Resolve how PULSE@Parkes grouped and timed the profiles. Keep both
   interpretations visible until the conversion is known. Complete the
   catalogue and processing checks before drawing astrophysical conclusions.
4. Trace deployed client and server versions, ingestion and RFI decisions.
   Historical impact requires evidence of both configuration and exposure.
5. Establish the [SkyView ground reference](skyview.md) before considering
   mobile measurements or a new observing proposal.
