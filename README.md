# Radio Sky

**What might be hiding in radio telescope recordings because of the way we search them?**

Years ago, we lent spare computing time to SETI@home. We started Radio Sky to
revisit that work with a different question. If we knew what was in a recording,
which signals would the original analysis recover, and which would it miss?

This is an independent radio astronomy project. Recovering a known pulsar,
characterising an unusual natural source, measuring a search's blind spots and
designing a better observation are all worthwhile outcomes. Technosignatures
are one part of that search.

**[First checkpoint · F01–F74](docs/checkpoint.md)** — What we can
conclude now, where we could stop and one optional validation test.
The [selective rerun proposal](docs/pilot.md) compares the measured
costs and potential gains of looking for a third signal in crowded data.
The [motion guide](docs/motion.md) explains which changes we can
measure in frequency and which would need repeat sky observations.

## What if a bright signal jumps in frequency?

A filter that protects a weak burst during a gap can fail when the
bright signal moves instead. We tested seven foregrounds on four
Arecibo recordings. Choosing when to follow the bright peak and
allowing a third search when two lines were strong raised recovery
from **64 to 122 of 448 injected bursts**. A match required the
right time, frequency and drift. Extra reports on 224 controls
rose from 65 to 69.

[![Where the search gained matches and where short bursts still failed](results/foreground-switch.svg)](docs/switch.md)

The [experiment and controls](docs/switch.md) show why brief signals
are still difficult. Of 224 bursts lasting 6.7 seconds, 66 had a
reported peak close to the right frequency and only 14 also matched
the drift. These tests measure our experimental search. The number
of missed signals in the historical archive remains unknown.

## What if the bright signal goes quiet?

Our experimental filter followed a weak burst into the gap left by
a brighter signal and removed the burst itself. We changed the filter
to stay close to the bright track when most of the recording supports
that choice. On six other Arecibo backgrounds, recovery rose from
zero to **452 of 864 injected bursts**. Neither version produced an
extra report on the 288 matching bright-only controls.

[![What the mask followed and how many gap bursts survived](results/gap-bursts.svg)](docs/gap-bursts.md)

The [gap study](docs/gap-bursts.md) shows where this works and
where it still fails. The [original peak audit](docs/peak-neighbours.md)
also shows why simply excluding a familiar peak can lose targets.
These are controlled tests of our own search. The number of missed
objects in historical observations remains unknown.

## What if a signal changes between visits?

A [third simulated visit](docs/third-visit.md) helped correct
ambiguous frequencies. Requiring a score improvement before revising
a pair raised correct matches from 128 to 160 out of 256 when the
motion continued. When it reversed, the same rule fell to 105.

In the earlier experiment we put a repeating carrier into pairs of
Arecibo recordings and changed
its frequency on the second simulated visit. Searching a wider range
of motion and checking each visit's clock offsets separately recovered
**203 of 384 pairs**, up from 121, when the change varied uniformly
over eight Fourier bins in either direction. For a small, fixed change
the narrower search won, 246 to 199.

[![Clock and frequency uncertainty in simulated repeat visits](results/clock-motion.svg)](docs/clock-motion.md)

Getting the frequency right on the first visit can hide a wrong answer
on the second. The [clock and motion study](docs/clock-motion.md)
shows when those errors occur and how the result changes with the
accuracy of the supplied pulse period.

## Can a pulse clock lead us to the wrong frequency?

A signal that repeats in time can produce several plausible frequency
peaks. We injected a weak carrier halfway between simulated pulses on
six older Arecibo recordings. In 384 simulated pairs of visits, refining
both the timing and the frequency raised correct identifications from
**133 to 248** at the same control workload.

[![Frequency errors around the carrier](results/clock-offsets.svg)](docs/clock-visits.md)

The refinement gained 154 matches and lost 39. Most remaining errors
were one pulse frequency away. When the carrier phase restarted each
rotation, a [separate power search](docs/clock-visits.md) located the
right broad frequency region in 281 of 384 trials but identified the
precise frequency in only 15. [How the single-visit tests led here](docs/pulse-blocks.md).

## Can the search hide the signal we're looking for?

When a bright signal fades, a filter can start removing the weak burst
we want to find. We [traced the effect to individual time segments](docs/interruptions.md)
and let two filters share one extra report. On six additional workunits
this recovered **35 of 48** central bursts, up from 29 with the more
aggressive filter alone.

The review workload changed sharply with the neighbour’s strength.
Our [GPU replay](docs/transfer.md) skipped 921 redundant passes while
preserving every report across 3,222 trials. On ten other backgrounds,
[calibrating across several strengths](docs/mixture.md) cut extra
reports from 323 to 55 at the cost of 210 continuous targets. We traced
94 of the original extra reports to matches with pre-existing peaks.

## Can we find a weak signal as a brighter one crosses it?

We added two drifting tones to 15 Arecibo recordings. Both tones
passed through the same frequency halfway through each recording.
Our previous search never identified both. When we excluded the
first peak only where it passed through each time segment, we
recovered **both signals in 49 of 120 trials**.

Then we let the brighter tone follow a curve. In one test, the
straight-line search issued two reports in every trial even with just
the bright tone added. Fitting the curve recovered **25 of 60 weak
signals**, up from zero. Extra reports on the corresponding bright-only
controls fell from 60 to two.

[![One signal crossing and the results with and without the weak target](results/crossing.svg)](docs/tracking.md)

These are injections with known frequencies. The fit also lost one
recovery in a straight-line test. [See the controls, failures, paired
counts and GPU implementation](docs/tracking.md).

## Do the same channels cause problems for two pulsars?

We compared the outermost 1 MHz channels of 21 receiver subbands with
channels farther inside each subband. On all ten additional Parkes dates,
both edges gave fewer matches to the local pulse profile than channels
8 MHz inward. The upper edge gave **6 matches out of 105** for Vela and
**0 out of 105** for J1644−4559. Eight channels inward the counts were
50 and 47.

[![Comparison across ten visits to two pulsars](results/parkes-edges.svg)](docs/parkes-check.md)

We checked whether moving closer to the reference profile explained
the result. The [difference persisted at equal reference distances](docs/parkes-check.md).
Within each subband and usable row the stored weights were identical.
When we [averaged channels](docs/parkes-average.md), omitting five
at each end improved the match count from 97 to 103 of 210. All
six gains came from the same band, 2496–2624 MHz.
Our [one-page question about channel selection](docs/parkes-edge-question.pdf)
includes a worked example and public data links. It remains unsent.

## What did a return visit reveal?

We followed the known Vela pulsar across five Parkes observations.
Of 511 frequency channels, 13 failed our pulse profile test in July.
**Eight of those 13 passed on a later visit.** Five passed on at least
two later visits.

[![Vela profile matches across five dates at Parkes](results/vela-returns.svg)](docs/returns.md)

Four of the five persistent misses fell at the upper edges of successive
128 MHz receiver subbands. We checked the other 21 subbands on the same
dates. The uppermost channel matched in 5 of 105 comparisons, rising to
21 one channel inward and 42 eight channels inward. [See the controls,
instrument context and open question for Parkes](docs/returns.md).

## Which search should get a place on the candidate list?

- **Unfamiliar modulation.** When both rate and spacing changed, a wider
  search located 201 of 7,168 injected signals versus 14 for the fixed
  models at equal control load. For the original pattern, the fixed
  models won by a wide margin. [Why we kept a separate search for
  bursts](docs/persistence.md).
- **Drifting signals.** A second pass around the strongest trial raised
  correct localisations from 17 to 31 on 32 new placements. Background
  peaks rose too. The RTX 4060 ran the initial search 4.61 times as
  fast as six CPU threads. [The fine search ran separately on the CPU](docs/drift.md).
- **Interference.** One published filter removed 12,690 reports matching
  27 weak injected targets. All 27 still had a match in the completed
  searches. [Trace the individual reports and targets](docs/drift.md).
- **Signals that change during transmission.** With a carrier and
  modulation rate change halfway through, limiting the carrier step
  recovered 679 complete tracks versus 200 with independent peaks at
  equal control load. [False steps and limits](docs/changes.md).
- **GPU refinement.** Both drift stages now run on the RTX 4060.
  Calibration on noise cut false alarms from 130 to 51 in 4,096 checks
  relative to reusing the coarse threshold. Preserving a second separated
  peak recovered 62 of 120 weak targets hidden by a steady neighbour.
  [Closer targets remained difficult](docs/refined-search.md).

[74 findings and individual checks](docs/findings.md) · [Paired gains and losses](docs/impact.md)
· [Latest experimental design](docs/revisit-protocol.md)

## Can we add an FM search without losing ordinary tones?

We kept the ordinary Fourier peak and allowed one more candidate for a
frequency-modulated signal or three related carriers. On four Arecibo
recordings, we injected each signal into 16,384 short blocks and compared
each block with its unmodified counterpart.

| Injected signal | Ordinary search | With second candidate |
| --- | ---: | ---: |
| Tone | 8,696 | 8,696 |
| Single FM carrier | 2 | 1,479 |
| Three carriers | 496 | 1,407 |
| Three with shared FM | 3 | 473 |

These counts exclude matches that also occurred without the injection.
For ordinary tones, one gain and one newly ambiguous match cancelled out.
**The price was 24 extra candidates** on the unmodified recordings,
from 167 to 191. Changing the modulation rate and carrier spacing together
reduced the last result to just five. [See the controls and limits](docs/dual-search.md).

The RTX 4060 ran this search **4.77 times as fast** as six CPU threads,
including GPU transfers. All winning bins and threshold decisions agreed
with the reference over 114,688 blocks. The [benchmark](docs/dual-search.md)
covers this detector separately from the historical client.

Two further checks concern the original search.

- [Overlapping frequency groups](docs/overlap.md) rescued some weak
  signals while displacing others under the same reporting limit.
- All 22 distinct [example inputs](docs/pulse-window.md) requested one
  beam crossing. Our [draft question for the project team](docs/review-brief.md)
  asks whether any production workunits used a longer pulse window.

## Earlier comparison on 15 Arecibo recordings

We tested a question from the start of the project. **Could several weak
carriers become recognisable if we looked for what they share?** We
injected equal-energy signals into recorded backgrounds and measured
how often each search found the correct centre frequency.

| Signal | Single FFT peak | Search including FM and three-carrier patterns |
| --- | ---: | ---: |
| Ordinary tone | 53.02% | 31.15% |
| Single FM carrier | 0.04% | 14.51% |
| Three unmodulated carriers | 3.23% | 13.38% |
| Three carriers with common FM | 0.005% | 5.32% |

The expanded search gained FM sensitivity and lost ordinary tones on
all ten evaluation streams. The five earlier streams set the thresholds.
Unmodified blocks triggered at 1.06% and 0.90% respectively.
[See the full comparison, including sidebands and failed cases](docs/modulation.md).

Two related v8 tests help explain how signals disappear.

- [Frequency grouping](docs/fg.md) retained all 15 test targets starting
  18.25 Hz from a strong neighbour. At 8.25 Hz even some controls
  matched. With disjoint frequency windows, just six survived.
- [Pulse window planning](docs/pulse-window.md) exposed inconsistent
  calculations when searching multiple beam crossings. An experimental
  build recovered the half-second pulse in both selected failures at
  four beams. The original one-beam configuration is unaffected by
  this discrepancy.

These are controlled tests of known injections. The number of missed
sources in historical observations remains open.

## Where can a weak signal disappear?

We tested a [standalone modification of the SETI@home v8 client](docs/lab.md).
It keeps searching after the first 30 reports, reserves room for spikes at
different frequencies and returns up to 30 detections. The original client
remains our reference.

We placed **36 new weak targets** among three stronger drifting tones on
six recorded Arecibo and Green Bank backgrounds. With eight peaks per
spectrum and the same short drift search, all 36 targets appeared somewhere
in the completed output. Here is how many survived each reporting rule
and a simulated server count check.

| Reporting rule | Targets retained |
| --- | ---: |
| First 30 reports | 0 / 36 |
| Group by frequency, then prioritise distinct 100 Hz intervals | 30 / 36 |
| Reserve spike slots and spread them across frequency | **35 / 36** |

The last target appeared 525 times. Its one retained spike ranked 11th
when only eight would pass. We reused six backgrounds, including two
subbands of one Voyager 1 observation. These results demonstrate a failure
mode under controlled conditions. **How often this happened in the archive
remains unknown.** The [sampling plan](docs/impact.md) specifies how to
measure gains, losses and coincidental matches per finding.

The figure traces six earlier cases that motivated the new test.

[![Matching reports through each selection step](results/field-stages.svg)](docs/fields.md)

[Findings and individual tests](docs/findings.md) · [Recorded backgrounds](docs/fields.md)
· [Voyager end samples](docs/voyager-tail.md) · [RTX 4060 benchmark and implementation options](docs/compute.md)

## Could a pulsar hide a signal? Would another pass help?

In [nine simulated mixtures](docs/clock.md), periodic noise pulses filled
all 30 stock report slots. Searching past that limit helped. A second,
timing-aware simulation found more gated signals but lost some continuous
tones. Removing an unrelated interferer on recorded backgrounds restored
four of six targets. We modelled repeat observations separately because
coverage, source activity and persistent interference all matter.

## How we got here

We compiled the SETI@home v8 CPU client and replayed the Voyager 1 data-channel
workunit. **All 30 detection records matched the supplied result byte for byte.**
With a 10,000-record limit, 9,977 records matched the longer reference exactly.
Only small differences in period and peak power remained.
[Build and replay the client](docs/client.md) · [How the limits work](docs/voyager.md)

We then generated a weak drifting tone and a stronger stationary tone. With
the weak tone alone the 30-record search recovered it in all 11 trials.
With both tones present, the first 30 detections all reported a single
frequency near the stronger tone in every trial.

| Two-tone test | Weak tone found |
| --- | ---: |
| Stop at the first 30 detections | 0 / 11 |
| Complete the short drift search | 11 / 11 |
| Complete the search, keep 30 records spread across 100 Hz intervals | 8 / 11 |
| Same approach with 10 Hz intervals | 11 / 11 |

The 100 Hz rule failed when the signals started 40 Hz apart. We tested the
10 Hz rule after seeing that failure. These examples demonstrate a selection
effect in controlled conditions. They cannot tell us how many celestial
signals, if any, the historical search missed. [See the injections, controls and costs](docs/injection.md).

### Does it work at other frequencies?

We fixed the scoring rule and ran [16 new two-tone trials](docs/offsets.md)
at different frequencies, strengths and separations. Again the first 30
records missed the weak signal in all 16. Keeping 30 records across 10 Hz
groups recovered it in all 16, even after applying the Voyager example's
per-type limits offline. The 100 Hz grouping recovered 11. This costs more
computing time because the client has to keep looking.

## What if one burst spans two workunits?

In a [separate simulation](docs/seams.md#searching-unknown-start-times-and-durations),
a 60-second burst was split evenly across two overlapping windows. We
searched eight possible start times, two durations and all frequency bins.
Searching each window separately recovered the correct frequency **34.2%**
of the time. Joining the samples with the overlap counted once recovered it
**57.5%** of the time. Both searches had about 1% false alarms on independent
noise. This tests an idealised detector in white noise.

## Vela · checking five observations

Public classroom profiles of the Vela pulsar showed a clear
[quarter-rotation delay](docs/vela.md), but the magnitude of the inferred
dispersion differed from expectations. We matched the classroom files to
their original CSIRO P595 observations from Murriyang, the Parkes radio
telescope. Using the archive time scale and a plausible alternative channel
grid reduced the mean absolute difference across five dates from 0.653
to 0.014 pc cm⁻³.

[![Comparison of classroom, trial and native Vela dispersion measures](results/vela-axes.svg)](docs/p595.md)

The actual conversion still needs confirmation. Even the background
fluctuations offer a way to check which channels went into each profile.
[Inspect the channel map and its controls](docs/p595.md#a-second-test-using-the-background)
· [Review the unsent question for Parkes](docs/parkes-question.md).

## What we are investigating

| Question | Progress | Next step |
| --- | --- | --- |
| Can we reproduce a known astrophysical signal? | [Five visits to Vela](docs/returns.md) | Confirm edge handling and how the teaching files were generated. |
| Can a long signal fall across workunit boundaries? | [Searches with unknown start times](docs/seams.md) | Test phase gaps and real interference. |
| Do all SETI@home reporters stop at the same count? | [Compared 2012 and 2025 source snapshots](docs/report-limits.md) | Trace historic deployment and downstream filters. |
| What would a distant observer see of Earth's radio activity? | [Equal-energy bursts on recorded backgrounds](docs/fields.md) | Compare [fixed and wider searches](docs/persistence.md) on new observations. |

## Run it yourself

From the repository root, Python 3.10 or later is recommended. The time
coverage calculation needs only the standard library.

```sh
python3 -m experiments.time_overlap
```

For the offline test suite and classroom profile analysis, install NumPy in a virtual
environment. The tests run offline using generated inputs and small committed results.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
python3 -m unittest -v tests.findings.test_f08_pulsar
python3 -m experiments.impact
```

The next commands download two small [PULSE@Parkes](https://research.csiro.au/pulseatparkes/data-analysis/)
text files, their classroom plots and one historical C++ file. The scripts verify their inputs.
Omit `--download` for subsequent offline runs.

```sh
python3 -m experiments.vela --download --plot results/vela.svg
python3 -m experiments.dispersion --download
python3 -m experiments.report_limits --download
```

To summarise the recorded-background experiments using the checked-in
tables, run `python3 -m experiments.field_summary`. The [full instructions](docs/fields.md#reproduce)
cover rebuilding and rerunning the client.

For the two boundary experiments run `python3 -m experiments.seams` and
`python3 -m experiments.search_windows`. The other
studies have additional requirements. The [v8 build](docs/client.md) uses
a SourceForge checkout and Ubuntu packages. The [archive analysis](docs/p595.md#reproduce)
uses Astropy and downloads about 550 MB of selected Parkes data. The
[two-pulsar replication](docs/parkes-check.md) uses about 1.2 GB of
additional public data. All observation files stay local.

## Longer-term options

The [first checkpoint](docs/checkpoint.md) separates completed work
from the options below. Each future phase needs its own decision.

1. **Check what we can recover.** Validate timing on real observations and
   establish a reproducible SETI@home baseline. Record what gets lost from
   the original samples through to the final candidate list.
2. **Build a virtual transmitter.** Vary modulation, relative motion, clock
   rates, beam direction and observing gaps. Include the Dark Forest idea as
   a scenario for limited observable emissions. Silence alone reveals no motive.
3. **Compare search methods.** Test cross-frequency patterns, drifting signals,
   periodic statistics and machine learning against conventional detectors at
   equal false-alarm rates. Include terrestrial interference and natural sources.
4. **Take a measured result to astronomers.** Prepare a reproducible example
   and one specific question for Parkes/CSIRO. Use evidence of lost sensitivity
   to motivate any future CSIRO or SKA observing proposal.
5. **Repeat observations.** Check a known field on separate dates. Record
   pointing, receiver band, interference and timing so that a missing signal
   can be interpreted in context.

See the [research plan](docs/research.md) for the experiment sequence and
the [project log](docs/log.md) for decisions, evidence and outstanding work.

## Research practice

Keep recordings in ignored `data/`, external source in `vendor/` and bulk
products in `out/`. Commit small derived results with a source identifier,
access date, digest, units, processing history, command, software version
and uncertainty or limitations. Check redistribution terms before sharing
third-party material. Radio Sky has no institutional affiliation.
