# Radio Sky

What could we learn from radio observations by changing how we search them?
This independent project grew out of volunteering for SETI@home. Reproducing a
known astrophysical measurement, characterising an unusual source and finding a
blind spot in a search are all useful outcomes.

| Question | Where to start |
| --- | --- |
| Could splitting the recordings hide a long event? | [First calculation and results](docs/time-overlap.md) |
| Can we recover a known pulsar's dispersion from Parkes data? | [First observational test](docs/research.md#parkes) |
| How do we test alternative signal models and the original code? | [Research plan](docs/research.md) |
| Would a mobile airship telescope improve the view? | [SkyView and the home-built receiver](docs/skyview.md) |

## Run the first calculation

From the repository root, using Python 3.8+ with the standard library only, run

```sh
python3 -m experiments.time_overlap
python3 -m unittest discover -s tests -v
```

The calculation uses published timing parameters. No historical client,
telescope data or simulated detection pipeline is needed. A 60 s event can
span two workunits even though all of its samples are recorded. The next
question is whether joining the samples improves detection at a fixed
false-alarm rate.

## Project boundaries

Keep analysis, experiment records and observing requirements here. The
airship design lives in the separate H2Use `assets` repository. SkyView is
one possible observing platform. No institutional affiliation is implied.

Keep original observations under ignored `data/`, external source checkouts
under `vendor/` and generated bulk outputs under `out/`. For each real result
commit a small manifest with the source URL or observation ID, access date,
usage terms, checksum, data product, units, processing history and software
revision. Record commands, configuration, random seeds and uncertainties.
Check redistribution rights before sharing any data or third-party code.
