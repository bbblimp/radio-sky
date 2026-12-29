# Follow-up design · preserved tone alerts and overlapping frequency groups

Record these comparisons before testing the new rules. Code and earlier
observations start at Radio Sky revision `2783e46`. We reuse previous
backgrounds and specifically identify new injections.

## F19 · Two reports can be better than one

Use the [F15 templates](modulation-protocol.md) and F16 sign model on
256-sample blocks. Keep the plain FFT peak and expanded-search winner as
separate candidates. Collapse duplicate frequencies. Report centre matches,
gains and losses, triggered blocks and distinct candidates. Use the five
earliest FG streams for thresholds only. Fix three policies.

| Policy | Plain peak quantile | Expanded peak quantile |
| --- | ---: | ---: |
| Plain | 99% | disabled |
| Preserve | 99% | 99.9% |
| Split | 99.1% | 99.9% |

The split gives the two branches a combined nominal 1% budget by the
union bound. Preserve allows up to 1.1%. These are calibration targets.
Score all unmodified evaluation blocks for actual load. Evaluate four PG
streams, previously used for v8 tests but new to the modulation study.
Use all six F16 signal families with fresh centres and phases, seed 260191
and zero-based PG index. Restore magnitudes with seed 19000 plus index.
Use energy 16 before requantisation. A correct centre is within half a
bin. Keep paired control coincidences and report per-stream variation.
No branch receives the injected frequency. Compare F21 CUDA results to
these CPU scores at the same thresholds.

## F20 · Does shifting half a group remove blind spots?

Stock search as in F14. Compare the existing spread list against two
offline alternatives on the same reports, preserving the original
non-spike slots and total budget of 30. Interleave ranked spikes from
the primary and a second 10 Hz grid displaced 5 Hz, skipping duplicate
reports. Also try admitting only spikes with FFT length at least 8,192
on the second grid. Evaluate both after the same eight-spike and
eight-autocorrelation limits. Compare two primary origins, 0 and 8.5 Hz.
Count positive-only, target-absent and coincident cases. A qualifying
match requires non-overlapping one-bin windows for target and neighbour.
Report mean frequency coverage on controls and check pulse retention.

First replay F14 crowd, close, near, pulse and mixed workunits. Then make
15 new paired trials on the same recordings. Draw a stationary neighbour
within 10 Hz above each old boundary, gap 7.5–12 Hz, amplitude 0.055–0.075
and alternate the side of the weak target. Both signs drift towards the
neighbour at 0.058 Hz/s. Use NumPy seed [260200, FG index] and restore
magnitudes with 20000 + index. Keep F14's outer interferers and pulse
carrier in both arms. Reuse the exact stock client. The selector may
use only the report sequence, type, frequency and FFT length.

## F21 · CUDA check

Apply the full F19 template bank, reduction and candidate decisions to all
four PG streams and all seven input cases. Compare each block with the
CPU search, including decisions near thresholds and ties. Measure warm
end-to-end compute with host transfers, separately from file I/O and plan
creation. Report hardware, precision, reference implementation and any
disagreements. This is independent of the v8 CPU client.

## F22 · Follow-up after inspecting F20

Interleaving recovered earlier close targets but displaced some new ones.
Test one alternative without changing the 30-report output or the eight
accepted spikes. Form a union of the spikes selected on the two grids,
skip identical input indices and apply the original farthest-frequency
rule again to the union, starting with the primary's first spike.
Break equal distances by primary order then secondary order. Keep the
original non-spike slots. Report losses as well as gains. Check the
primary and interleaved lists before and after the eight-spike cut to
distinguish displacement in the 30 from displacement by the type limit.

Apply this rule to the same FG comparisons as an exploratory follow-up.
Before reading its results, specify a separate check on all four PG
backgrounds. Use three independent placements each, RNG seed [260220,
PG index, placement], with boundaries at 1,700, 2,200 and 2,700 Hz.
Use F20's ranges, alternating side by PG index plus placement. Keep
a common restoration per stream (seed 22000 plus PG index). The PG
samples have been used elsewhere but these placements and outputs are
new. The 12 pairs represent four recordings. Keep both tested origins.
