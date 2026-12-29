# Can the search keep its ordinary tones?

**Yes, if we allow a little more output.** The [earlier search](modulation.md)
chose a single winner from all the signal models. A strong score from a
different model could displace an ordinary tone. This time we keep the
plain Fourier peak when it passes its existing threshold. We allow a
second report for a different centre frequency if the expanded search
passes a stricter threshold.

## F19 · What changes at the same input energy?

Each row has 16,384 injected blocks from four Arecibo PG workunits. A
success requires at least one reported centre within half a Fourier bin
of the injection. The gain and loss columns count changes **on the same
blocks**, relative to the plain search. For three carriers, a sideband
alone does not identify the centre.

| Signal | Plain | Preserve | Gained / lost | Split | Gained / lost |
| --- | ---: | ---: | ---: | ---: | ---: |
| Tone | 8,697 | 8,698 | 1 / 0 | 8,546 | 1 / 152 |
| Single FM carrier | 3 | 1,480 | 1,477 / 0 | 1,480 | 1,477 / 0 |
| Three carriers | 497 | 1,408 | 911 / 0 | 1,391 | 911 / 17 |
| Three with common FM | 3 | 473 | 470 / 0 | 473 | 470 / 0 |
| Common FM, centre shifted 0.4 bin | 1 | 49 | 48 / 0 | 49 | 48 / 0 |
| Common FM, wrong spacing and modulation rate | 4 | 6 | 2 / 0 | 6 | 2 / 0 |

Zero losses under **preserve** follow from how it retains the plain
candidate. They depend on having the second slot available. One extra tone was
recovered. On a different block the added branch matched the expected
frequency even without the tone, making a previous success ambiguous.
Excluding such coincidences gives **one gain and one loss**, leaving
8,696 tone matches under both plain and preserve. The corresponding FM
counts are 2 and 1,479. For the mismatched case, only five preserve matches
survive this check. The search is sensitive to its assumed signal pattern.

| Unmodified blocks | Blocks triggering | Fraction | Distinct candidates |
| --- | ---: | ---: | ---: |
| Plain | 167 | 1.019% | 167 |
| Preserve | 188 | 1.147% | 191 |
| Split | 170 | 1.038% | 172 |

Preserving tone sensitivity cost **24 more candidates (+14.4%)** on
these 16,384 control blocks. Split came closer to the original load,
at the cost of 152 previously correct tone detections. The control blocks
can contain interference or real emission. These rates measure review
load. Historical false-alarm rates remain unknown.

[Per-stream counts and coincidences](../results/dual-search.csv) include
`absent` for any centre match on the paired control and `both` for matches
on both arms. The `positive_gain` and `positive_loss` columns compare
successes after excluding those coincidences under each policy. The four preserve FM counts range from 365 to 377 per 4,096
blocks. Common FM ranges from 105 to 127. Preserve triggers on 41 to 53
control blocks per stream. The four streams are the relevant units for
checking variation. Blocks share recording conditions and recur across
signal families. The PG data had been used for [client tests](fields.md)
and were new to the modulation study.

### What was fixed before scoring?

The [protocol](continuation-protocol.md) at revision `78b040b` specifies
the three policies. We calibrated on the five earliest [FG streams](fg.md)
only. We used 256 complex sign samples per block. The plain 99th percentile
was 10.038257. Split raises that to the 99.1st percentile, 10.144036.
Both alternatives require an expanded score above the 99.9th percentile,
14.045967. Nominal upper bounds from adding the two calibration tails are
1.1% for preserve and 1% for split. They need not hold on different data.

For each PG workunit, we drew unobserved magnitudes conditional on the
recorded signs, added each test signal at energy 16, then kept only the
new signs. The original control round-trips exactly. We drew centre bins
80–175 and random phases once per block. The [signal models](../experiments/modulation.py)
use either one or three carriers with a 13-bin spacing. The modulation
index is 2 at three cycles per block. The mismatch uses 16 bins and
3.5 cycles. The search tries the unmodified signal and four corrections
at equally spaced phases, with single peaks and triplets spaced 13 or 19
bins. No injected frequency is passed to the search. See the
[implementation and seeds](../experiments/dual_search.py).

## F21 · Timing the same search on the desktop

We timed sign conversion, five phase hypotheses, five FFTs, scores at
3,520 possible centres and model combinations per block, reduction to
two winners and three threshold comparisons. Each batch contains 4,096
blocks. GPU time includes copying 2 MiB in and 80 KiB out. We excluded
calibration, injection, file I/O, fixture packing, plan creation, duplicate
removal and checking the reported centres against the injections.

| Implementation | Repetitions per batch after warm-up | Median ms per batch |
| --- | ---: | ---: |
| NumPy, double precision | 3 | 165.301 |
| FFTW, single precision, one CPU thread | 5 | 22.356 |
| FFTW, single precision, six CPU threads | 5 | 4.453 |
| CUDA and cuFFT, single precision | 15 | 0.933 |

We took the median of 28 batch medians. On this run the GPU processed the
search **4.77 times as fast** as the six-thread CPU. Individual six-thread
medians ranged from 3.90 to 4.70 ms and GPU medians from 0.906 to 0.943 ms.
They were timed separately under desktop load. This comparison covers the
new detector. A full v8 workunit also needs drift trials, other signal
searches, reporting and I/O.

[All 114,688 blocks](../results/dual-timings.csv) agreed with NumPy on
both winning bins and all threshold flags. The largest absolute score
differences were 0.00001267 for FFTW and 0.00001217 for CUDA. The nearest
reference score was 0.00005133 from an applicable threshold. The
[checker](../experiments/check_dual.py) regenerates the inputs, cuts and
reference outputs, then verifies the native outputs. Ties favour the
earlier template, score family and bin. Agreement on these inputs leaves
open the possibility of a changed winner on closer ties elsewhere.

Tested on 29 December 2026 with a Ryzen 5 7600, RTX 4060, driver 580.196.07,
CUDA 12.6, cuFFT 11.3, GCC 11.4, FFTW 3.3.8, Python 3.10 and NumPy 1.21.5.
The [C++](../client/dual-cpu.cpp) and [CUDA](../client/dual-search.cu)
programs run locally, separately from BOINC.

## Reproduce

Use the [pinned checkout and FG archive](fg.md#reproduce). The scientific
comparison requires no CUDA device. For timings also prepare the FFTW
sysroot via [the build](client.md) and set `CUDA_HOME` and `SM` on
the make command if different from `/usr/local/cuda` and `89`.

```sh
python3 -m experiments.dual_search > out/dual-search.csv
cmp out/dual-search.csv results/dual-search.csv

python3 -m experiments.dual_search --export > out/dual-export.csv
cmp out/dual-export.csv results/dual-search.csv
make -f scripts/dual.mk out/dual-cpu out/dual-search
OMP_DYNAMIC=false out/dual-cpu > out/dual/native.csv
out/dual-search > out/dual/gpu.csv
python3 -m experiments.check_dual > out/dual-timings.csv
```

Offline checks use `python3 -m unittest tests.findings.test_f19_dual`
and `python3 -m unittest tests.findings.test_f21_compute`. Timing values
will vary. The next scientific test should compare at matched candidate
load after persistence checks and include unrelated interference.
