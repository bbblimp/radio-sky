# F16 · Repeat the modulation comparison on sign samples

Follow-up specified after F15 and before measuring modulation results on
FG. We use the [15 FG streams](fg-protocol.md) again. Split by header
time. Use the five **earliest** streams only to calibrate thresholds,
the remaining ten only to evaluate them. Keep both 29 March 2010 streams
on the same side. These are held out for the modulation comparison.
They also appear in the separate reporting experiment.

Each stream supplies 4,096 consecutive, non-overlapping blocks of 256
complex sign pairs at the recorded 9,765.625 Hz. No resampling. Keep
the same cycles per block, energies and phases in distribution as F15.
A bin is now 38.14697 Hz. Restore conditional Gaussian amplitudes using
the same seeds as F14, scale to unit mean noise power in the model,
inject at energy 16, then requantise each coordinate to ±1/√2.
Uninjected controls must reproduce the original signs. Use seed 160163
plus the FG index as the random stream key for centres and phases.

Compare the frozen FFT and expanded searches from F15. Add one exploratory
alternative motivated by the pure-tone and off-grid losses in F15. Try
both the integer grid and a half-bin shift. On each grid take the larger
of the ordinary peak score and the expanded score minus ln(14). The 14
additional families are four FM-only and ten triple templates. This
weights the two branches before calibrating the final maximum.

Use each method's own 99th percentile on unmodified calibration blocks.
Record crossings on the unmodified evaluation blocks, including rates
per hour of actual exposure. Treat them as background triggers since
the recordings have no source truth labels. For each injected family
compare threshold crossings, centres within 0.5 bin inclusive, and
paired gains and losses relative to the integer-grid FFT. Report
coincidences with the uninjected centre test and variation across streams.
The same frames recur across signal classes. Do not multiply exposure.
This is a short-window detector study independent of the v8 client.
