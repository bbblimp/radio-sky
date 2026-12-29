# Do the filters work on different recordings?

**The shared rule helped with bursts on six additional Arecibo
workunits. Its review cost depended strongly on the bright signal.**
At the original energy ratio it produced three extra reports in 336
bright-only controls. With a weaker neighbour that rose to 84.
A threshold calibrated at one strength did not control workload
across the other strengths.

The [follow-up](mixture.md) tests pooled and conditional thresholds
and traces extra reports to peaks in the unmodified inputs.

## Which observations were new?

We downloaded [Lunatics Test WUs](http://lunatics.kwsn.info/index.php?action=downloads;sa=view;down=18)
on 30 December 2026. The seven-workunit benchmark was posted by
ToeBee on 19 July 2011. We compared the first 262,144 decoded bytes
of each file with the existing reference and every [FG and PG
recording](fg.md). TW7 contained exactly the reference signs. TW1–TW6
had distinct sample hashes and nonoverlapping header times. Their
dates span 1999 and 2002, with three workunits on 22 February 1999.
These are six backgrounds from four dates. Their original telescope
tapes have not been independently verified.

Each declares 1,048,576 two-bit complex samples. We normalised CRLF
line endings, decoded the payload and used exactly the declared
sample count. This ignores two surplus bytes in most files and 7,682
in TW4. We verified that repacking with zero padding preserved every
consumed byte. The [manifest](../results/tw-sources.csv) lists all
seven inputs including the exclusion. We also checked the results
with TW4 omitted.

## F50 · Change signal strength and duration

We applied the [F49 filters](interruptions.md) without changing any
thresholds. The search retains its first detection, then measures the
strongest nearby peak within 96 bins in each of 16 time segments.
Filter 8 excludes a narrow region around peaks above power 8.
Filter 12 requires power above 12, keeping more of the data.
The shared rule allows filter 8 the first chance to report a second
signal. If it declines, filter 12 can use the slot. The shared rule
has its own two frozen report thresholds. It can issue at most two
reports, including the primary.

Each recording contributed eight weak carrier placements crossed by
seven bright neighbour shapes. Each cell below represents 336 trials
on the same 48 placements. The weak carrier has energy 128. The ratio
refers to total injected energy before sign quantisation. For a hit
we require a reported frequency within half a bin at the midpoint
and drift within 0.01 Hz/s. A matching report in the corresponding
control disqualifies the hit.

| Energy ratio | Filter 8 hits | Filter 12 hits | Shared hits | Filter 8 extras | Filter 12 extras | Shared extras |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 4× | 151 | 102 | 152 | 38 | 125 | 84 |
| 16× | 153 | 120 | 153 | 2 | 13 | 3 |
| 64× | 140 | 120 | 143 | 53 | 35 | 49 |

Hits count correct continuous weak signals. Extras count additional
reports when only the bright signal was injected. All 1,008 bright-only
inputs triggered the first search. None of the six unmodified workunits
did. The weak signal alone was recovered in 25 of 48 placements.

The shared rule at 16× exchanged one gain for one loss relative to
filter 8. It gained 34 and lost one relative to filter 12. The 4×
corner case accounted for 44 of the 84 extra reports. At 64× the
sinusoidal frequency excursion accounted for 40 of 49. Across the
three ratios the shared extras correspond to 8.38, 0.30 and 4.89
reports per **simulated input hour**. The controls repeat backgrounds
and always include an injected bright neighbour. These rates measure
workload in this test. The historical false-alarm rate remains unknown.

Without TW4 there were 280 trials per ratio. At 4×, 16× and 64× the
shared rule recovered 126, 129 and 118 continuous targets, with 69,
3 and 43 extra reports on the respective controls.

### What if the weak signal is brief?

The bright signal went silent for four segments (26.84 seconds).
We changed the duration of the weak burst while keeping its energy
fixed. The burst either shared the centre of a central gap or began
at the start of an initial gap. An eight-segment burst extended beyond
the gap. Here are the results at 16×, each out of 48 placements.

| Burst and length | Weak alone | Filter 8 | Filter 12 | Shared |
| --- | ---: | ---: | ---: | ---: |
| Central, two segments | 35 | 4 | 20 | 12 |
| Central, four segments | 40 | 29 | 35 | 35 |
| Central, eight segments | 42 | 37 | 35 | 38 |
| Initial, two segments | 18 | 2 | 9 | 8 |
| Initial, four segments | 38 | 16 | 37 | 29 |
| Initial, eight segments | 41 | 30 | 34 | 33 |

Sharing gained six central four-segment bursts and lost none against
filter 8. For two-segment central bursts filter 12 alone recovered
eight more than the shared rule. Early bursts are also sensitive to
the reference time. Scoring at the active centre instead of projecting
forward to the workunit midpoint raised the shared counts for the
three initial durations from 8, 29 and 33 to 18, 43 and 37.

[Per-trial peaks](../results/transfer-scores.csv) · [All outcomes](../results/transfer-summary.csv)
· [Gains and losses](../results/impact.csv)

## F54 · When can the GPU skip a search?

On the same 3,222 inputs we compared a [CUDA implementation](../client/refine-search.cu)
that makes the decision during the search with the F50 replay that
computes both alternatives on every trigger. In a segment where both
filters act, they use the very same measured peak. When the sets of
active segments are identical, or both filters fall back to the same
straight path, the second scan would produce the same winner. Its
score threshold is higher. A rejection by the first filter then
guarantees rejection by the second.

| Decision | Workunits | Median search time |
| --- | ---: | ---: |
| Primary below threshold | 36 | 14.03 ms |
| Filter 8 accepted | 1,106 | 23.50 ms |
| Equivalent second scan skipped | 921 | 23.50 ms |
| Filter 12 accepted | 238 | 32.96 ms |
| Both declined | 921 | 32.95 ms |

The GPU issued **exactly the same reports** as the offline rule.
We checked every primary, branch, secondary score, frequency bin and
drift rate. Of 3,186 primary triggers only 1,159 required the second
filter. The timed stages on the RTX 4060 took 85.93 seconds across
the triggers, compared with an estimated 94.67 seconds using F50's
measured stages and skipping only after acceptance. That estimate
comes from a different run. Timing varies with system load.

Including quiet cases, the replay used 86.43 seconds, equivalent to
0.899 seconds per simulated input hour. Timing includes sample transfer,
GPU transforms, peak measurement and synchronous return of the results.
It excludes input preparation, file I/O, plan and phase table setup and
logging. This is one frequency resolution and drift range in a standalone
experiment. The historical v8 client remains unchanged.

[Original stage timings](../results/transfer-timing.csv) · [Replay decisions](../results/shortcut.csv)
· [Replay timings](../results/shortcut-summary.csv)

## Reproduce

The [design](transfer-protocol.md) was fixed at `b57a1b5` for F50 and
`72cf148` for F54. We used the existing [pinned source](client.md),
[FG archive](fg.md#reproduce), Python 3.10.12 and NumPy 1.21.5.
The older archive was served over HTTP. Its digest identifies this copy
without authenticating the publisher. We read only named data entries
in memory. No downloaded program runs.

```sh
mkdir -p data/lunatics out
curl -fL --max-filesize 3000000 -o data/lunatics/testWUs.zip 'http://lunatics.kwsn.info/index.php?action=downloads;sa=downfile&id=18'
echo '18f958e9dda937dcac306bb7fb7ca6b3344f5fbb106b2426087348164a887679  data/lunatics/testWUs.zip' | sha256sum -c -
python3 -m experiments.older_inputs > out/tw-sources.csv
cmp out/tw-sources.csv results/tw-sources.csv
```

The [clock experiments](clock-visits.md) require only the inputs above.
For F50 and F54 add the [CUDA and FFTW setup](refined-search.md#reproduce).
Allow 806 MiB for packed fixtures, plus logs. F50 uses the committed
F47 calibration scores. The [NumPy checks](../results/transfer-reference.csv)
covered one input per workunit across all strengths and both continuous
and burst signals. All 36 coarse and fine winners agreed in bin and
drift, with absolute score differences below 0.00025.

```sh
make -f scripts/dual.mk out/refine-search
python3 -m experiments.transfer_inputs
python3 -m experiments.transfer_inputs --verify
out/refine-search transfer
python3 -m experiments.transfer_scores > out/transfer-scores.csv
python3 -m experiments.transfer_scores --timing > out/transfer-timing.csv
python3 -m experiments.transfer_reference > out/transfer-reference.csv
cmp out/transfer-scores.csv results/transfer-scores.csv
cmp out/transfer-reference.csv results/transfer-reference.csv
python3 -m experiments.shortcut --cuts > out/transfer/cuts.txt
out/refine-search shared
python3 -m experiments.shortcut > out/shortcut.csv
```

The shortcut verifier compares against all committed F50 decisions.
Replaying on a different device may change floating-point results.
The two timing tables and individual replay times can vary. The
following offline steps check summaries from the committed evidence.

```sh
mkdir -p out
python3 -m experiments.transfer > out/transfer-summary.csv
python3 -m experiments.shortcut --summary > out/shortcut-summary.csv
cmp out/transfer-summary.csv results/transfer-summary.csv
cmp out/shortcut-summary.csv results/shortcut-summary.csv
python3 -m unittest tests.findings.test_f50_transfer tests.findings.test_f54_shortcut
```
