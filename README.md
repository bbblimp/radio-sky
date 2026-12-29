# Radio Sky

**What might be hiding in radio telescope recordings because of the way we search them?**

Years ago, we lent spare computing time to SETI@home. We started Radio Sky to
revisit that work with a different question. If we knew what was in a recording,
which signals would the original analysis recover, and which would it miss?

This is an independent radio astronomy project. Recovering a known pulsar,
characterising an unusual natural source, measuring a search's blind spots and
designing a better observation are all worthwhile outcomes. Technosignatures
are one part of that search.

## First observation · Vela

Two public observations from Murriyang, CSIRO's Parkes radio telescope,
show the same pattern. The pulse moves by about **a quarter of a rotation**
between the outer channels of each file. Even the small changes in spacing
between successive channels recur.

[![Vela pulse lag across eight channels and the difference between observations](results/vela.svg)](docs/vela.md)

The difference between the two lag curves is just **0.148 bins RMS** on a
1,024-bin rotation. The classroom plots show a **22.6 ms delay** across
112 MHz. Their apparent dispersion measures are about 1% below a catalogue
value from another epoch. The processing history is still an open question. [Read the analysis, controls and limitations](docs/vela.md).

## A known spacecraft signal · Voyager 1

SETI@home supplied two result files for the same observation. We compared
them record by record through the first 30 detections. Those 30 match exactly,
all at zero trial drift. The longer run contains **1,058,290 detection records**
and reaches many other drift trials. This gives us a way to test how processing
order affects what gets reported. [See the comparison and the two stages of filtering](docs/voyager.md).

## What we are investigating

| Question | Progress | Next step |
| --- | --- | --- |
| Can we reproduce a known astrophysical signal? | [Two Vela observations compared](docs/vela.md) | Verify metadata against the original Parkes products. |
| Can a long signal fall across workunit boundaries? | [Calculated coverage for seven durations](docs/time-overlap.md) | Inject signals before splitting and measure recovery. |
| Do all SETI@home reporters stop at the same count? | [Compared 2012 and 2025 source snapshots](docs/report-limits.md) | Build an official client from a documented deployment. |
| What would a distant observer see of Earth's radio activity? | [Simulation and detection plan](docs/research.md#signals-worth-testing) | Compare tones, bursts and related carriers at equal received energy. |
| Could a mobile telescope find a quieter view? | [H2Use SkyView feasibility study](docs/skyview.md) | Establish a ground reference with a home-built hydrogen-line receiver. |

## Run it yourself

From the repository root, Python 3.10 or later is recommended. The time
coverage calculation needs only the standard library.

```sh
python3 -m experiments.time_overlap
```

For the full test suite and the Vela analysis, install NumPy in a virtual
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

The optional [Voyager experiment](docs/voyager.md#reproduce) uses a larger
SourceForge checkout and runs entirely locally once the files are available.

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
