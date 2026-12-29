# What happens at the last available result slot?

[Korpela et al. (2025), §V](https://arxiv.org/html/2506.14718v1) describe an
early stop when a workunit exceeds eight spikes or thirty detections. A useful
first question is whether each reporter treats equality in the same way.

**Update from the official snapshot.** The 2025 source has consistent
post-write checks in all five reporters. The separate spike count is limited
during server ingestion. [Voyager 1 results and code locations](voyager.md).

## A historical observation

We examined a [2012 third-party copy of the SETI@home client](https://github.com/asimonov-im/seti_boinc/tree/2fd153d0e736142bebd3fa7539cd1fa6d5ea79a0).
In [analyzeReport.cpp](https://github.com/asimonov-im/seti_boinc/blob/2fd153d0e736142bebd3fa7539cd1fa6d5ea79a0/client/analyzeReport.cpp#L138-L177)
the reporters check the current total before writing, then increment it on
success. Let L be the configured total limit. The table shows whether the
local overflow check fires if execution reaches that check.

| Reporter | Line | L − 1 | L | L + 1 |
| --- | ---: | --- | --- | --- |
| Spike | 142 | No | Yes | Yes |
| Gaussian | 162 | No | No | Yes |
| Triplet | 280 | No | No | Yes |
| Pulse | 391 | No | No | Yes |

For example, at a count of 30 and a limit of 30 the spike guard fires.
The Gaussian guard alone would allow one more write. The separate spike
limit, caller logic, error handling and runtime configuration can all change
the actual outcome. This is a source-level difference in one historical
copy. We have no evidence that it affected an archived observation.

## Reproduce the comparison

```sh
python3 -m experiments.report_limits --download
```

The [script](../experiments/report_limits.py) verifies a fixed SHA-256 digest,
extracts the four pre-write conditions and evaluates them at the boundary.
It never executes third-party source. Omit `--download` for a cached file.
The source retrieved on 2026-12-29 matched Git blob
`a261bf33742a22fffa93bed5db2fb1233b573bff`. Preserve LF line endings.
The historical copy is separate from the [project source cited by the team](https://sourceforge.net/projects/seti-boinc/).

## What would establish scientific impact?

1. Match an official client revision and BOINC dependencies to a deployed
   workunit version. Record compiler, flags, sample input and configuration.
   Build and run the stock test workunit before changing anything.
2. Trace callers, checkpoint recovery and overflow handling. Test totals
   around L and spike counts around eight, changing only the final event type.
   Compare emitted XML, exit state and downstream acceptance.
3. Inject a faint known signal after a burst of interference. Compare stock
   processing to a run that completes every drift trial. Measure recovery,
   false positives and runtime across injection positions.
4. Quantify affected workunits only if configuration and deployment records
   are available. Keep an implementation difference distinct from the
   deliberate processing cap and from an actual missed detection.
