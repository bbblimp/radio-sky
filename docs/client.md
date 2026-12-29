# Standalone SETI@home v8 on Linux

We compiled the headless CPU client from the [SETI@home project source](https://sourceforge.net/projects/seti-boinc/).
It runs locally without a BOINC account, project uploads or a running BOINC
service. We used it to replay a known spacecraft transmission and to
[run synthetic workunits](injection.md).

## Build and repeat the two Voyager tests

From the repository root on Ubuntu 22.04 x86-64 with Git, Bash, curl,
GNU make, dpkg-deb, GCC/G++ 11, Python 3.10 and NumPy available, run

```sh
bash scripts/build-seti.sh
python3 -m experiments.replay
```

Allow about 1 GB for the checkout and build. The [build script](../scripts/build-seti.sh)
fetches a shallow source snapshot if it is absent, verifies four Ubuntu
packages against pinned SHA-256 digests and extracts them under ignored
`vendor/`. No system installation or root access is needed. Reuse a clean
pinned source tree. For another replay use a fresh folder, for example
`python3 -m experiments.replay --output out/replay2`. The client restarts
from local checkpoints when given the same directory, so the replay script
refuses to reuse existing run directories.

| Component | Tested configuration |
| --- | --- |
| Upstream Git revision | `5b28be211280b60d003c11c582568af25a358cd4`, 28 March 2025 |
| Client banner | setiathome_v8 8.00, Revision 4057 |
| Processor | AMD Ryzen 5 7600 |
| Compiler | g++ 11.4.0, GNU C++11, -O2, SSE/SSE2 with SSE3 compilation for its own unit |
| BOINC application libraries | 7.18.1, Ubuntu 7.18.1+dfsg-4 |
| FFTW | single precision, Ubuntu 3.3.8-2ubuntu8 |
| Mode | CPU standalone, no graphics |

The [local makefile](../scripts/seti.mk) reads upstream's C++ source list
and uses the shipped Linux configuration with graphics disabled and the
compiler identity updated. ARM assembly is omitted. No upstream detection
code was edited. This is one reconstruction of the application, with no
claim of binary identity to any volunteer release. Compiler diagnostics
include legacy formatting warnings. Runtime selection of vector functions
can change the final floating-point digits.

## Voyager data-channel replay

The [archived comparison](voyager.md) established what is present in the two
supplied results. The [new replay](../experiments/replay.py) executes the
client on the supplied workunit. In the second run the **only input change**
is the total result cap from 30 to 10,000. Both retain the original type limits.
The header contains four extra zero-valued fields in the new output. We
compare detection records in order, excluding the header and best-of summaries.

| Total cap | Reference | Exact records | Zero drift | Nonzero drift |
| ---: | --- | ---: | ---: | ---: |
| 30 | Supplied standard file | 30 / 30 | 30 | 0 |
| 10,000 | First 10,000 of the supplied long file | 9,977 / 10,000 | 191 | 9,809 |

The 23 differing records vary only in period (8 records, largest absolute
difference 0.00000191 seconds) or peak power (15 records, largest absolute
difference 0.0000153). All other compared fields agree, including record
types, frequencies, trial drifts and times. The 10,000 detections comprise
6,344 spikes, 2,856 autocorrelations, 520 pulses and 280 triplets.

This is a bounded replay. The count of 1,058,290 in the earlier investigation
comes from the supplied file. More records can be many trials of the same
source. The useful question is whether an unrelated, weaker signal can fail
to reach the output. The [injection experiment](injection.md) tests this directly.

## Separate reference workunit

The upstream `reference_work_unit.sah` carries an Arecibo receiver
configuration and a March 2000 timestamp. It is also the template for our
injections. To replay it unchanged, allow tens of minutes and run

```sh
python3 -m experiments.replay --reference
```

Our run finished with BOINC status 0 after resuming from a 24.32% checkpoint.
The same 22 detections appeared in the same order as in
`reference_result_unit.sah` (13 spikes, one autocorrelation, two triplets
and six Gaussians). Six were byte-identical. Only three fields differed.

| Field | Records with a difference | Largest absolute difference |
| --- | ---: | ---: |
| peak_power | 11 | 0.00000573 |
| chisqr | 4 | 0.00002540 |
| null_chisqr | 5 | 0.00002528 |

A record may contribute to several rows. Values in the last column are
rounded up. No frequency, time or drift difference appeared in this run.

## Other trial runs

We stopped two exploratory Voyager runs at their time budgets. The
300,000,000-cap data-channel run reached a saved checkpoint of 18.54%
after a 20-minute budget. The separate carrier workunit reached a saved
checkpoint of 5.86% with a 10-minute budget. These are progress estimates,
and neither partial file contributes to the results above.
