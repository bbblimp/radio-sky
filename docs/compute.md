# Would Rust, CUDA or OpenACC help?

**The RTX 4060 helped most when the samples stayed on the card.** The [baseline](client.md)
already uses C++, SSE and single-precision FFTW. The [new selector](lab.md)
reduces output size while still doing the drift search. Its CPU time was
similar to that of a completed stock run. It still constructs XML for every
report. Measure chirp correction, transforms, power and peak selection,
periodic searches, reporting and I/O separately before choosing a rewrite.

## F13 · FFTW and cuFFT on the same desktop

On 29 December 2026 we compared an AMD Ryzen 5 7600 using one CPU thread
with an NVIDIA GeForce RTX 4060 (8,188 MiB). Each row processes the same
1,048,576 complex samples. The batch column counts independent transforms
per call. All times are milliseconds per batch.

| FFT length | Batch | CPU | GPU resident | GPU round trip | Speedup resident | Speedup round trip |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2,048 | 512 | 0.707 | 0.0253 | 1.389 | 27.95× | 0.51× |
| 8,192 | 128 | 2.020 | 0.0292 | 1.391 | 69.26× | 1.45× |
| 65,536 | 16 | 3.015 | 0.0604 | 1.422 | 49.95× | 2.12× |
| 1,048,576 | 1 | 8.356 | 0.0907 | 1.445 | 92.12× | 5.78× |

The [five runs](../results/fft-4060.csv) each record the median of 15
warm calls per method after one warm-up, excluding plan creation. The
table takes the median across those five measurements for each column.
Speedup divides CPU time by GPU time before rounding. The CPU uses
FFTW's estimate planner. Resident time includes device synchronisation.
Round trip includes uploading 8 MiB and downloading 8 MiB each call.

For 512 short transforms the CPU finished in about half the time of a
GPU round trip. Keeping the inputs and outputs on the GPU reversed that
result. The next useful comparison is to upload each workunit once,
try several drift rates and return just the candidate peaks. These
numbers describe an isolated FFT operation. A complete v8 timing and
a comparison with all CPU cores remain open.

The [probe](../scripts/fft-probe.cpp) generates an on-bin carrier and a
weaker off-bin neighbour in every segment. Both backends perform forward
single-precision transforms. All 3,285 segment checks across the five runs
found the expected peak on both backends. The maximum relative L2 error
across the 20 batch comparisons was 2.808 × 10⁻⁷, below the 10⁻⁵ limit.
These are repeated deterministic inputs. Faint signals near a threshold
and tied ranks need separate tests.

## Reproduce

The [stock build](client.md) supplies FFTW 3.3.8. We used Ubuntu 22.04,
g++ 11.4.0, CUDA runtime 12.6.77, cuFFT 11.3.0.4 and driver 580.196.07.
The first build linked to CUDA 11.5 and cuFFT 10.6, which returned
`CUFFT_INTERNAL_ERROR` on this machine. Rebuilding the unchanged probe
with the installed CUDA 12.6 toolkit succeeded. The optional probe target
prefers `/usr/local/cuda` when available. Override `CUDA_HOME` to select a
toolkit and use `-B` to rebuild after switching.

```sh
make -B -f scripts/seti.mk CUDA_HOME=/usr/local/cuda-12.6 out/fft-probe
out/fft-probe --cpu-only
out/fft-probe > out/fft-comparison.csv
```

Run the last command five times with distinct output filenames to repeat
the study. Check for a zero exit status each time. The committed CSV adds
a run number to each row. The [offline test](../tests/findings/test_f13_fft.py)
checks this evidence without requiring a GPU.

## F21 · A detector running on both processors

The [FM and three-carrier benchmark](dual-search.md) extends the test to
five phase hypotheses, transforms, scoring, peak selection and threshold
decisions. Including transfers, the RTX 4060 took 0.933 ms per batch
compared with 4.453 ms for six CPU threads. The CPU and GPU agreed with
the reference on all 114,688 blocks. The historical client's drift trials
and pulse folding are separate workloads.

## F27 · Batched drift correction

The [21-rate benchmark](drift.md) runs 336 long transforms per workunit
after phase correction and returns a peak per drift trial. Including
transfers it took 5.272 ms on the GPU and 24.307 ms with six CPU threads.
The setup includes a reusable 168 MiB phase table. The subsequent local
refinement has a separate CPU implementation.

## F32 · Both drift stages on the GPU

The [refined benchmark](refined-search.md) keeps the coarse winner on
the GPU and immediately launches a finer search. Both passes together
took a median 14.03 ms on the GPU and 62.19 ms on six CPU threads.
That timing excludes the optional F36 second-candidate pass.

## Implementation choices

| Route | First experiment | What would justify continuing? |
| --- | --- | --- |
| C++ | Keep numeric candidates until output and reuse FFT plans. Compare against the exact emitted order. | Less XML and allocation time without changing frequencies at bucket boundaries. |
| Rust | Port the input parser and bounded selector first. Isolate [FFI](https://doc.rust-lang.org/nomicon/ffi.html) to FFTW or cuFFT behind wrappers enforcing buffer ownership, layout and plan lifetime. | Clearer ownership or lower measured cost. Using the same FFT kernel leaves much of its cost unchanged. |
| CUDA | Use reusable batched [cuFFT](https://docs.nvidia.com/cuda/cufft/index.html) plans. Upload a workunit once, compute drift corrections, power and top peaks on device, copy back compact candidates. | Lower end-to-end time including transfers, planning and final ranking. Bound workspace when batching drift trials. |
| OpenACC | Try [compiler directives](https://docs.nvidia.com/hpc-sdk/compilers/openacc-gs/index.html) on independent chirp and power loops. Keep an enclosing device data region and pass device pointers to cuFFT where supported. | Comparable throughput with fewer changes to the reference loops. Check transfer traces and compiler reports. |

Compare cold starts and repeated workunits, single CPU core and all-core
throughput, memory, wall time and energy per observing hour. Include noise,
pulsars, near-threshold tones, tied peaks, drift-grid edges and high report
counts. Check raw numerical differences, ranks, the final retained list and
false alarms per hour. Keep the same thresholds and search volume for speed
comparisons. Evaluate any added coverage separately with [paired
injections](impact.md). A faster FFT alone cannot fix a reporting cap.
