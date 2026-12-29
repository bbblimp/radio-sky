# Would Rust, CUDA or OpenACC help?

**Keep the reproducible v8 build as the reference. Start with a batched FFT
comparison and a profile of the complete search.** The [baseline](client.md)
already uses C++, SSE and single-precision FFTW. The [new selector](lab.md)
reduces output size while still doing the drift search. Its CPU time was
similar to that of a completed stock run. It still constructs XML for every
report. Measure chirp correction, transforms, power and peak selection,
periodic searches, reporting and I/O separately before choosing a rewrite.

## A comparison the desktop can run

After the [stock build](client.md), with the CUDA toolkit development headers
and libraries on the compiler's search path, run from the repository root

```sh
make -f scripts/seti.mk out/fft-probe
out/fft-probe --cpu-only
out/fft-probe > out/fft-comparison.csv
```

The [probe](../scripts/fft-probe.cpp) uses 1,048,576 synthetic complex samples
per batch. Every segment has an on-bin carrier and a weaker off-bin neighbour.
Both backends run forward single-precision transforms. We check the strongest
bin in **every** segment and require relative L2 error below 0.00001 across
the GPU and CPU spectra. Exit status must be zero before using the CSV.

The times are medians of 15 warm runs, excluding plan creation. The CPU
column measures single-threaded FFTW with the estimate planner. The GPU
columns measure execution with inputs already resident, including a device
synchronisation, and a separate run including both host transfers.
This isolates one operation. It omits the rest of the detector.

A desktop `nvidia-smi` query confirmed a GeForce RTX 4060 with 8,188 MiB
and driver 580.196.07. The benchmark compiled against CUDA 11.5. Its
execution environment allowed the hardware query separately but exposed
no NVIDIA device files to the benchmark itself. CUDA initialisation
returned `CUDA_ERROR_NO_DEVICE`. CPU peak checks passed at all four lengths.
Run the comparison from a desktop terminal with access to that device.
**GPU correctness and speed remain unmeasured.** Record the device, driver,
toolkit, cuFFT, CPU, FFTW and compiler versions with a successful run.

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
