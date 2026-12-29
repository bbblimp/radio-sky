# Where does a weak signal disappear?

We followed known weak tones through the SETI@home v8 client on recorded
Arecibo and Green Bank backgrounds. Three choices mattered. How many peaks
does the client examine in each spectrum? When does it stop searching?
Which reports are first in line when the server counts spikes?

**The clearest example** comes from the Voyager data channel. With three
additional interfering tones, the eight-peak search reported 1,078 matches
to a weak injected signal. Our 30-record selection kept two. Neither made
it through an eight-spike count filter. Looking only at the final list
would hide the fact that the detector found the signal.

![Six trials comparing matching reports before and after selection](../results/field-stages.svg)

Each row shows the same target in the left and right experiments. The first
two columns in each block compare *separate runs* with and without the three
added tones. The last two columns follow the crowded run through selection.
Multiple matches can come from the same signal. Zero means no report met
our track test.

## What we tried first

The [previous simulation](offsets.md) recovered 16 out of 16 weak targets
when the detector kept looking and we selected 30 reports across 10 Hz
intervals. We fixed a [protocol](field-protocol.md) before testing recorded
backgrounds. The [first matrix](../results/fields.csv) contains 90 client
runs, including target-absent controls and six real early stops.

One setting comes directly from the workunit headers. All six request
one spike per spectrum. In the [pinned code](client.md),
`client/spike.cpp` lines 95–156 test successive power maxima above the
threshold, skipping the DC bin. Changing `spikes_per_spectrum` to four
lets other peaks compete. Neither this change nor raising the total
cap requires editing the client.

| Cases with a matching target, out of six | First 30, one peak | Full search, one peak | Full search, four peaks | Keep 30 by 10 Hz, four peaks |
| --- | ---: | ---: | ---: | ---: |
| Target added to the recording | 4 | 6 | 6 | 6 |
| Target plus a stronger steady tone | 0 | 2 | 6 | 6 |
| Equal-energy burst plus steady tone | 0 | 6 | 6 | 6 |
| Target plus three drifting tones | 0 | 2 | 6 | 6 |

“Full” here means finishing our **shortened** search with both drift
limits at 0.08 Hz/s. None reached the 300,000-record safety limit. On the
six steady pairs the actual capped runs matched the first 30 detections
of the longer one-peak runs byte for byte. We use prefixes for other cases.
The burst lasts a quarter as long at twice the amplitude. Equal energy
applies before quantisation. We also require the match time to fall within
that quarter. Concentrating the energy helped in this small test.

## The same 30 reports can give different outcomes

We applied the [standard Voyager data-channel count rule](voyager.md)
offline to the same 30 selected records in three orders. Keep the first
eight spikes and first eight autocorrelations. The other types have no
additional count limit in that configuration. This is a common test
condition imposed across all streams. In particular, the carrier workunit
itself has much higher type limits. We did not run the server or its
interference checks.

| Order of selected reports | One peak | Four peaks |
| --- | ---: | ---: |
| Original client order | 8/24 | 8/24 |
| First representative of each 10 Hz interval, then duplicates | 14/24 | 19/24 |
| First representative of each 100 Hz group, then the rest in 10 Hz priority order | 15/24 | 24/24 |

The selector first takes one representative from each new 10 Hz interval
in arrival order, then fills spare slots with early duplicates. Stop at 30.
The **100 Hz step changes only the order** of those records. We added it
after seeing failures in this matrix. Its perfect development result
justified another test. The selector never sees the target track.

## A tougher check with six new placements

We kept the three drifting interferers, varied target amplitude and drew
new offsets in three ranges for each Voyager subband. We also drew new
amplitudes within the original quantisation bins. These are new injections
into the same observation. The two nearest targets began 23.1 and 33.0 Hz
from the 1,510.79 Hz interferer. The first 30 records missed all six targets
with both peak settings.

| Target recovered, out of six | Four peaks | Eight peaks |
| --- | ---: | ---: |
| Recording plus target only, complete search | 6 | 6 |
| Recording plus target and three interferers, complete search | 4 | 6 |
| Crowded, 30 selected by 10 Hz intervals | 4 | 6 |
| After type limits, 10 Hz priority alone | 0 | 0 |
| After type limits, 100 Hz group priority | 3 | 4 |

We added the target-only runs after observing the two four-peak misses.
The eight-peak runs were a follow-up to the same failures. We checked
that all 18 four/eight input pairs differ only in the local peak setting.
The wider search recovered both previously missing tones. The two nearest
targets were still lost after the type limit. Each shared a 100 Hz group
with one of the strong signals and had to wait behind the first pass over
groups. This is a reason to test other orderings on new observations.

[Four-peak runs](../results/priority.csv) · [Eight-peak runs](../results/priority8.csv)
· [Generator](../experiments/priority_check.py)

## Controls and cost

No target-absent run matched its assigned track. The first matrix has
18 such inputs at each peak setting and the follow-up has six at each
setting. These are paired controls with little independent exposure.

How much room is there for a chance match? Each eligible report covers a
range of possible starting frequencies at the fixed trial drift. For each
target-absent run we take the union of those intervals within 750–4,700 Hz
above the subband base and divide by 3,950 Hz. This gives the exact chance
that a uniformly drawn starting offset would meet our rule on that output.
Repeated reports covering the same offsets count once. We chose this
diagnostic during analysis.

In the first matrix, after type limits, mean coverage increased from
**0.182%** for the first 30 at one peak to **0.391%** for grouped selection
at four peaks. More frequency diversity can also retain more unrelated
reports. Only about 8.7 minutes of distinct observation time are represented.
We cannot estimate survey false alarms per hour from these trials.

| Steady pair, six-run medians | CPU seconds | Elapsed seconds | Peak memory | Raw result size |
| --- | ---: | ---: | ---: | ---: |
| Stop at 30, one peak | 4.99 | 7.01 | 91 MiB | 0.036 MB |
| Finish, one peak | 7.83 | 9.84 | 91 MiB | 3.59 MB |
| Finish, four peaks | 8.20 | 10.21 | 91 MiB | 5.83 MB |

Client cost includes writing the long file. Selection was performed
afterwards and costs extra. Only the final lists have equal record budgets.
Different record types can have different byte sizes. Timings use GNU time
on an AMD Ryzen 5 7600 running concurrent jobs. They are indicative. Hardware,
load and the chosen vector routines affect results.

## What was recorded

| Key | Header time on the observation date | Receiver | Added target offset (Hz) |
| --- | --- | --- | ---: |
| PG0009 | 2007-01-27 02:52:03 | Arecibo beam 2, pol 1 | 2,221.31 |
| PG0395 | 2007-04-02 23:37:48 | Arecibo beam 5, pol 0 | 2,674.17 |
| PG0444 | 2008-02-14 08:00:23 | Arecibo beam 0, pol 1 | 3,143.73 |
| PG1327 | 2007-01-08 17:13:30 | Arecibo beam 5, pol 1 | 1,923.53 |
| carrier | 2016-09-19 18:46:13 | Green Bank, subband 201 | 2,351.69 |
| data_channel | 2016-09-19 18:46:13 | Green Bank, subband 203 | 2,966.39 |

The [SETI@home source archive](https://sourceforge.net/projects/seti-boinc/)
supplies the benchmark files. We used revision
`5b28be211280b60d003c11c582568af25a358cd4`, accessed 2026-12-29.
The [loader](../experiments/recordings.py) pins paths and SHA-256 digests.
The DynWUs occur in multiple snapshots and versions. We found four distinct
payloads and used their v7 headers with the v8 client. Their observing
metadata come from the headers. We have no separate raw tapes to verify
their processing history. In the one-peak background runs three returned
zero detections and PG1327 returned one triplet.

The two Green Bank files come from one Voyager observation. They contain
a strong spacecraft signal, a useful test of crowding. The team's
[front-end paper, §VI](https://arxiv.org/html/2506.14718v1) describes
Breakthrough Listen's 19 September observation and gives a different time
from these headers. We use the files' own Julian dates throughout and
make no assumption that these are the precise samples in Figure 6.

Each file contains a nominal 1,048,576 complex samples, at 9,765.625 Hz
for Arecibo and 11,444.091796875 Hz for Green Bank. Arecibo supplies one
sign bit per component. Green Bank supplies two bits per component. See
the [four-sample check](voyager-tail.md) for the explicit Green Bank ending.
For injections, we draw standard normal amplitudes conditional on the
stored bins. The Green Bank thresholds are zero and ±0.98159883 in model
units, following `splitter_pfb/mb_dotransform.cpp`. We assume fixed unit
scale and independent draws within bins. Re-encoding without any injection
returns all input symbols. The actual analogue amplitudes and cross-channel
correlations within those bins are unknown. Interferers in the added
scenarios are simulated. A measured terrestrial interference survey
remains to be done.

The [scorer](../experiments/field_scores.py) looks for a spike or Gaussian
with FFT length at least 2,048 within one bin of the expected frequency.
A match indicates that the frequency location survived. It does not
establish the drift, message content, source identity or historical loss rate.

## Reproduce

Follow the [v8 build](client.md). The offline summary and plot need only
NumPy and the checked-in CSVs.

```sh
python3 -m experiments.field_summary
python3 -m experiments.field_plot
```

With the pinned source, client and GNU time, the following commands run
126 workunits in fresh directories. Allow about 1 GB of output space
and several minutes. Keep the output directories separate.

```sh
python3 -m experiments.field_trials --jobs 3
python3 -m experiments.field_scores > out/fields.csv
python3 -m experiments.priority_check --run --jobs 3 > out/priority.csv
python3 -m experiments.priority_check --run --peaks 8 --jobs 3 > out/priority8.csv
```

Omit `--run` from the last two commands to re-score existing results.
The [field generator](../experiments/field_trials.py) specifies all amplitudes,
frequencies and seeds. The CSV columns from `matches` to `filtered_grouped`
are counts apart from `first_match`, the one-based first matching index.
Coverage columns are fractions. Times are in seconds, peak resident memory
in KiB and file size in bytes.
