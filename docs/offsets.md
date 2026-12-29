# Does the 10 Hz grouping generalise?

## Protocol fixed before the runs

Keep the [initial location test](injection.md) and both grouping widths.
Use 16 new seeds, 3100–3115. For each seed draw a target uniformly from
1,900–3,900 Hz in complex baseband. Cross amplitudes 0.045, 0.055, 0.065 and
0.075 with four separation ranges (15–24, 35–55, 90–140, 650–1,100 Hz).
Draw a gap uniformly within each range. Keep the target drift at +0.058 Hz/s,
the stationary tone below it at amplitude 0.25 and the two search limits at
0.08 Hz/s. Use independent white Gaussian noise per seed and identical noise
within each triple of target only, both, and interference only. The last
case checks the same absent target track. No tuning to individual cases.

Use the first 30 records from each completed search as the early list.
Compare with the whole search, the 100 Hz and 10 Hz rules. For the first 30
and both orderings of the 10 Hz selection, also apply the [Voyager example's
count filter](voyager.md) offline. Keep the first eight spikes and first
eight autocorrelations, with no type limit on other records. In the original
order sort selected indices ascending. In priority order emit the earliest
record of each group first, then fill with duplicates in original order.
This models one potential server configuration. The reference workunit has
no explicit per-type limits. We omit database insertion, RFI checks and
sky association.

Count a recovery if at least one match survives. Report interference-only
matches separately. Include all 16 seeds even if a target alone fails.
Small samples, one drift, on throughout, no other emitters. These trials
cannot establish a survey-wide detection or false-alarm rate.

## Results on the 16 new cases

All 48 client runs finished below the 300,000-record safety limit. With both
tones present the complete searches returned 6,936–7,663 records. Each cell
below counts workunits with a match, out of 16.

| Records scored | Target only | Both | Interferer only |
| --- | ---: | ---: | ---: |
| First 30 | 16 | 0 | 0 |
| Entire short drift search | 16 | 16 | 0 |
| 30 selected with 100 Hz groups | 16 | 11 | 0 |
| 30 selected with 10 Hz groups | 16 | 16 | 0 |
| First 30, then type limits | 16 | 0 | 0 |
| 10 Hz, chronological, then type limits | 16 | 16 | 0 |
| 10 Hz, priority, then type limits | 16 | 16 | 0 |

Changing the separation alone does not predict success with the wide groups.
At 40.3 Hz separation the wide rule kept a match (3101). At 42.9 Hz it
missed (3105). The absolute position relative to a group boundary matters.
The 10 Hz rule retained just **one or two** target records per two-tone file.
In this test the steady tone and target always start more than one narrow
interval apart and move farther apart. Multiple interferers, closer spacing,
a changing drift direction or an intermittent signal could alter the result.

The first 30 are prefixes of longer runs in this follow-up. We checked
that approximation directly in the original [44 paired runs](injection.md).
The injected frequencies are unknown to the selector. The scorer uses
them, so 0/16 interference-only matches measures accidental coincidence
with these known tracks. It says little about a search across all possible
tracks. We then tested the same rule on [archived workunits](fields.md) with
added interferers. That experiment recorded costs, accidental coincidences
and losses that a longer search alone could not fix.

## Reproduce

After the [client build](client.md), run in a fresh output directory.
The optional `--jobs` argument controls concurrent clients. Omit `--run`
to re-score existing output.

```sh
python3 -m experiments.offsets --run --jobs 3 > results/offsets.csv
```

[Source](../experiments/offsets.py) · [All trials](../results/offsets.csv).
The result columns from `matches` onward count matching records, so use
a nonzero value for a successful workunit. Frequencies in the table are
rounded for display. The generator uses the full draws.
