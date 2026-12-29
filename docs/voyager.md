# Voyager 1 · where the detection limit acts

**Why this example matters.** The SETI@home team supplied two results from
the same Voyager 1 data-channel workunit. Here is a real spacecraft signal,
a known source and a direct test of what survives when processing stops early.
The paper [describes this example in §VI](https://arxiv.org/html/2506.14718v1).
We independently counted the supplied records. Our [standalone client
replays](client.md) reproduce all 30 standard detection records and check
the first 10,000 detections of the long run.

| Detection records | Standard output | Raised limits |
| --- | ---: | ---: |
| Spikes | 27 | 422,719 |
| Pulses | 1 | 245,266 |
| Triplets | 2 | 12,137 |
| Autocorrelations | 0 | 378,168 |
| Gaussians | 0 | 0 |
| **Total** | **30** | **1,058,290** |
| Of these, records with zero trial drift | 30 | 191 |

The first 30 detection records are byte-for-byte identical. The workunit
headers match after removing the three limit values. In the longer file
1,058,099 records carry nonzero trial drift. In the short file none do.
This demonstrates a dependence on processing order. A large number of
detections of a bright spacecraft does not imply a large number of distinct
transmissions or a particular loss rate for weak astronomical signals.

## Why are there 27 spikes if the spike limit is eight?

In the [official source](https://sourceforge.net/p/seti-boinc/code/), snapshot
`5b28be211280b60d003c11c582568af25a358cd4` dated 2025-03-28, the limits act
at different stages.

1. **Client output.** In `client/analyzeReport.cpp` lines 187–192, 213–218,
   248–253, 383–388 and 522–527, all five reporters increment after writing
   and check whether the total has reached the limit. The standard header
   sets the total to 30. The longer file sets it to 300,000,000.
2. **Server ingestion.** In `assimilator/sah_assimilate_handler.cpp` lines
   281–301 and 355–378, the server counts each type separately. Zero disables
   that type's cap. The standard header sets spike and autocorrelation limits
   to eight. The raised-limit header sets both to zero. If the standard
   configuration is used at ingestion, only eight of those 27 spikes pass
   this count check. We did not query the historical database.

The [2012 comparison](report-limits.md) shows a different check in older
code. Neither snapshot identifies every client version used by volunteers.

## Reproduce

Allow roughly 1 GB of local space. From the project root, fetch the pinned
source once into an empty directory. The files remain outside Radio Sky's Git
history. Skip the Git commands if the snapshot is already available.

```sh
git init vendor/seti-boinc
git -C vendor/seti-boinc fetch --depth=1 https://git.code.sf.net/p/seti-boinc/code 5b28be211280b60d003c11c582568af25a358cd4
git -C vendor/seti-boinc checkout --detach FETCH_HEAD
python3 -m experiments.voyager
```

The [streaming reader](../experiments/voyager.py) pins SHA-256 digests for
`client/test_workunits/voyager_data_channel_result.sah` and
`voyager_data_channel_unlimited_result.sah`. It counts only the five named
record types, excluding best-of summaries. This avoids requiring a closing
XML root in the early-stopped output. Retrieved from SourceForge 2026-12-29.
Keep the original line endings.

**Follow-up.** The [injection study](injection.md) tests a weak drifting tone
together with a bright steady signal and compares two ways to retain 30 records.

A [later sample audit](voyager-tail.md) checked the text payload lengths
of both Voyager workunits. The [recorded-background trials](fields.md)
use both subbands as backgrounds for controlled injections.
