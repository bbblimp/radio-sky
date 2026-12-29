# A standalone experiment inside SETI@home v8

Can a client keep looking after its first 30 detections and still send a
small result? We built a separate local executable and tested it with
known signals. The pinned stock client remains available for comparisons.
No work is submitted to BOINC.

## What changed

The [generator](../scripts/prepare-lab.py) verifies three upstream source
digests and writes modified copies under `out/lab/`. When the cap is 30,
the lab client finishes the configured search and passes reports of all
five types to a [bounded selector](../client/retention.hpp). The active list
holds at most 30 detections. Final ordering uses additional temporary copies.
Best-of summaries remain separate. The detector still serialises each report.

* **Grouped** retains the first report per 10 Hz interval relative to the
  subband base, up to 30, filling unused slots with the earliest repeats.
  It puts the first representative of each 100 Hz interval first.
* **Spread** also protects the earliest spikes from up to eight distinct
  10 Hz intervals so a stream of pulses cannot fill every slot. Within
  the resulting spike slots, emit the first grouped spike, then repeatedly
  choose the spike farthest from its nearest emitted neighbour. Break ties
  by original rank. This can displace useful pulses and favour outliers.

The server count check is an [offline simulation](fields.md), including
the first eight spikes and eight autocorrelations. The trials use a short
drift search capped at 0.08 Hz/s in magnitude. A track match is a qualifying
spike or Gaussian within one bin at the report time, FFT length at least
2,048. It does not identify a source or validate the whole drift trajectory.

## Two checks

[Forty inputs](../results/client-lab.csv) include the earlier Voyager
challenge, recorded Arecibo backgrounds and simulated pulsars. Both native
policies examined 557,090 reports each and kept 1,110 across these inputs.
All **40 of 40** grouped lists matched offline selection in exact detection
order and content. Of six earlier crowded Voyager targets, the first 30
kept zero, grouped kept four and spread kept six after the count check.

| Method | Total result bytes | Median CPU seconds per input |
| --- | ---: | ---: |
| Stock, completed short drift search | 264,383,498 | 9.65 |
| Grouped | 1,221,637 | 9.87 |
| Spread | 1,213,222 | 9.93 |

The stock score uses the first 30 records of each completed run. Its costs
include writing the full list. A true early stop can finish much faster.
The new clients wrote under 0.5% as many bytes. These timings establish
no speed advantage. See the [compute plan](compute.md).

**Fresh placements after fixing both rules.** We added three interfering
tones and used eight peaks per spectrum. Each of six re-encoded benchmark
backgrounds received three near and three wider placements. Frequencies
were drawn uniformly above the interferer at 1,510.79 Hz, amplitudes from
0.035 to 0.08 and sample drift fixed at +0.058 Hz/s.
The [generator](../experiments/blind_offsets.py) paired each full stock
search with a native spread run on the same input apart from the cap.
It also ran a target-absent pair per background, for 84 runs total.
Grouped scores come from the offline rule.

| Separation | Full search | First 30 | Grouped after counts | Spread before counts | Spread after counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 10–50 Hz | 18/18 | 0/18 | 12/18 | 18/18 | 17/18 |
| 60–250 Hz | 18/18 | 0/18 | 18/18 | 18/18 | 18/18 |

The [remaining miss](../results/new-offsets.csv) was 13.11081 Hz away
on the Voyager data channel. The full search produced 525 matches. One
survived selection, ranked **11th among spikes**, outside the first eight.
All 36 target locations were clear in their shared negative controls.
These checks use four Arecibo examples and two simultaneous Green Bank
subbands. Reusing them gives little information about the blind false-alarm
rate, pulse losses or [archive prevalence](impact.md).

## Reproduce

Start with the [stock build](client.md) and GNU time. The fresh challenge
can run independently of the earlier field and pulsar replays.

```sh
make -f scripts/seti.mk -j4 out/lab/radio-sky
g++ -std=c++11 -O2 -Wall -Wextra -Iclient tests/test_retention.cpp -o out/test-retention
out/test-retention
python3 -m experiments.blind_offsets --run --jobs 3 > out/new-offsets.csv
```

For the 40-input check, first run the [field experiments](fields.md#reproduce)
and [pulse client runs](clock.md#reproduce) in their default directories.
Then run `python3 -m experiments.client_lab --run --jobs 4 > out/client-lab.csv`.
Omit `--run` to re-score existing outputs. Use fresh directories for new runs.

The executable requires `-standalone` first, a 30-report `work_unit.sah` and
a fresh directory without BOINC initialisation, checkpoint or result files.
Selection is in memory and cannot resume. Leave `RADIO_SKY_SPREAD` unset for
grouped. Its presence selects spread, even if set to zero. The timing-aware
search in the [clock study](clock.md) is a separate Python experiment.
