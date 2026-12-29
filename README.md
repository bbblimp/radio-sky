# Radio Sky

**What might be hiding in radio telescope recordings because of the way we search them?**

Years ago, we lent spare computing time to SETI@home. We started Radio Sky to
revisit that work with a different question. If we knew what was in a recording,
which signals would the original analysis recover, and which would it miss?

This is an independent radio astronomy project. Recovering a known pulsar,
characterising an unusual natural source, measuring a search's blind spots and
designing a better observation are all worthwhile outcomes. Technosignatures
are one part of that search.

## Where can a weak signal disappear?

We injected weak tones into archived SETI@home samples from Arecibo and
Green Bank. **Finding a signal and keeping it are two separate problems.**
In the toughest follow-up, we placed six targets among three added drifting
tones on the two Voyager 1 subbands. The first 30 reports missed all six.
With the client looking for up to eight peaks in each spectrum and finishing
a short drift search, all six appeared. We kept 30 reports spread across
frequencies. Four targets survived the simulated server count limits.

[![Matching reports through each selection step](results/field-stages.svg)](docs/fields.md)

Both remaining losses were close to a stronger signal. A wider search
also costs more and can keep unrelated detections. The six placements
share one observation. They demonstrate how losses occur under test
conditions and give no estimate of how often this affected the archive.

[Recorded-background experiment](docs/fields.md) · [Check the last four Voyager samples](docs/voyager-tail.md)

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
| Can we reproduce a known astrophysical signal? | [Five matched Vela observations](docs/p595.md) | Confirm how the teaching files were generated. |
| Can a long signal fall across workunit boundaries? | [Searches with unknown start times](docs/seams.md) | Test phase gaps and real interference. |
| Do all SETI@home reporters stop at the same count? | [Compared 2012 and 2025 source snapshots](docs/report-limits.md) | Trace historic deployment and downstream filters. |
| What would a distant observer see of Earth's radio activity? | [Equal-energy bursts on recorded backgrounds](docs/fields.md) | Compare FM and related carriers at equal energy. |
| Could a mobile telescope find a quieter view? | [H2Use SkyView feasibility study](docs/skyview.md) | Establish a ground reference with a home-built hydrogen-line receiver. |

## Run it yourself

From the repository root, Python 3.10 or later is recommended. The time
coverage calculation needs only the standard library.

```sh
python3 -m experiments.time_overlap
```

For the offline test suite and classroom profile analysis, install NumPy in a virtual
environment. The tests use synthetic inputs and run offline.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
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
uses Astropy and downloads about 550 MB of selected Parkes data. All inputs
stay local.

## Where this leads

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
5. **Build and observe.** Start on the ground. Compare sites and instrument
   noise before testing altitude. The [SkyView airship concept](https://h2use.com/portfolio/skyview-the-radio-telescope/)
   gives us a reason to measure when mobility helps.

See the [research plan](docs/research.md) for the experiment sequence and
the [project log](docs/log.md) for decisions, evidence and outstanding work.

## Research practice

Keep recordings in ignored `data/`, external source in `vendor/` and bulk
products in `out/`. Commit small derived results with a source identifier,
access date, digest, units, processing history, command, software version
and uncertainty or limitations. Check redistribution terms before sharing
third-party material. Keep original airship engineering in the separate H2Use
project. Radio Sky has no institutional affiliation.
