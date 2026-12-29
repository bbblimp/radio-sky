# Did any SETI@home MultiBeam workunits request more than one beam crossing?

**Technical discussion draft · 29 December 2026 · Unsent**

Radio Sky is an independent project investigating how radio searches
respond to known signals injected into archived backgrounds. We would
welcome help identifying the historical settings for the SETI@home
MultiBeam pulse search.

## Why the setting matters

In the v8 CPU source we examined, pulse search planning and pulse folding
scale the segment duration differently. For a fast scan crossing A beam
widths in a workunit of L time samples, a setting of B beam crossings
gives approximately L/(A × B) samples in planning and L × B/A in folding.
At B = 1 these agree. At B = 4 they differ by a factor of 16, which can
exclude Fourier transform lengths before folding.

We selected two fast-scan Arecibo test workunits, FG53024 and FG76516.
Both originally specified one crossing. We injected periodic signals
and deliberately set B = 4. For a half-second period the stock client
missed both. Changing only the planning calculation recovered both.
Both variants missed a 0.8-second test. The injections stayed visible
throughout the scan, so a moving source could behave differently.

The [published design, §IV.3](https://arxiv.org/html/2506.14718v1)
describes one crossing. All 22 distinct benchmark payloads in our
[header inventory](pulse-window.md)
also specify one crossing. We have no evidence of a missed astronomical
source or of any production workunit using four crossings.

## What would resolve the question?

Was `analysis_config.pulse_beams` ever different from 1 in a production
MultiBeam workunit, and did any client override the header value?

A pointer to an existing configuration history or a confirmation that the
setting was fixed would be very helpful. If aggregate counts are available,
the useful denominator is unique production workunit IDs, grouped by
receiver, processing epoch, analysis configuration ID and effective
`pulse_beams` value, including missing values. Please distinguish test
work and count resubmissions only once. Client version information,
where available, would help identify which implementations to replay.
No raw recordings, volunteer details or host identifiers are needed.

If a different value was used, we would reproduce the corresponding
version and test signals with a moving beam response before estimating
any change in sensitivity.

[Source and replay instructions](pulse-window.md) · [Planner results](../results/pulse-plan.csv)
· [Period controls](../results/pulse-challenge.csv) · [Independent Parkes timing question](parkes-question.md)
