# Can a bright signal crowd a weaker one out of the results?

**Yes, for these constructed workunits.** We used an unmodified SETI@home
v8 CPU client to search for a weak drifting tone. With the tone alone, a
30-record limit was enough in all 11 trials. When we added a stronger steady
tone, none of the first 30 records matched the weaker one. Continuing the
same search recovered it in all 11 cases.

This is an example of an algorithmic selection effect. It cannot tell us
how often such combinations occurred in the historical recordings.

## Can we keep the output small?

We tried keeping the earliest record from each previously unrepresented
frequency interval. Fill any remaining slots with the earliest duplicates.
Stop adding new intervals at 30. The selector sees frequencies and arrival
order only. The target frequency is used afterwards for evaluation.

| Both tones present | Stop at 30 | Complete short search | Keep 30, 100 Hz groups | Keep 30, 10 Hz groups |
| --- | ---: | ---: | ---: | ---: |
| [White noise, 1,221 Hz separation](../results/retention.csv) | 0/5 | 5/5 | 5/5 | 5/5 |
| [Reference signs, 1,221 Hz separation](../results/reference-signs.csv) | 0/3 | 3/3 | 3/3 | 3/3 |
| [White noise, 40 Hz separation](../results/nearby.csv) | 0/3 | 3/3 | 0/3 | 3/3 |

Each cell counts workunits with at least one matching record. In the initial
five pairs the first match was at record 1,218–1,339. All five initial
30-record lists were occupied before that point. The complete runs returned
7,636–7,758 records. On the same machine the median client wall time from
one-second log timestamps increased from about 5 to 8 seconds. Median
reported operation counts rose from 19.35 to 47.72 billion. These are
illustrative timings with concurrent work. The selector ran offline and
its cost is additional. Limiting the output saves space but still requires
computation.

**A failure worth preserving.** The wide grouping put the two nearby signals
in the same interval. Keeping the first record in that interval favoured the
stronger signal. The 10 Hz alternative was examined after seeing this failure.
We treat it as an exploratory comparison. Shifting the group
boundaries, adding more than 30 distinct signals or allowing frequency drift
to cross many intervals could all change the result.

## Experiment design

- [Generator](../experiments/inject.py) · 1,048,576 complex samples at
  9,765.62 samples/s. One bit each for the real and imaginary signs. The
  signal replaces the payload of the upstream reference workunit. Inherited
  sky coordinates and epoch serve only to keep the file format intact.
- The complex target starts at one quarter of the sample rate, has amplitude
  0.06 and drifts by +0.058 Hz/s. The steady interferer has amplitude 0.25 at
  one eighth of the sample rate, or 40 Hz below the target's starting frequency.
  Both persist for the entire workunit. Noise has unit standard deviation
  per quadrature before quantisation.
- Seeds 2401–2405 use independent Gaussian draws. Seeds 2406–2408 use the
  supplied reference workunit's two-bit signs and independently drawn
  half-normal magnitudes. With no injected tone the signs round-trip exactly.
  This preserves the sign pattern but cannot recover original amplitudes.
  These three seeds share a background. Seeds 2409–2411 use Gaussian noise
  and the nearer interferer.
- For each seed we ran noise alone, interference alone, target alone and
  both together. Each of these four payloads was searched twice. We changed
  only the total cap between paired runs (30 or 300,000). Both trial drift
  limits were reduced to 0.08 Hz/s in every synthetic workunit to keep this
  a small test. No run reached 300,000 records. These are **88 client runs**.
  We verified all 44 input pairs and every short output matched the start
  of the corresponding long detection list byte for byte. In each two-tone
  run all first 30 records had the same reported frequency.
- [Scoring](../experiments/retention.py) · A spike or Gaussian from an FFT
  of at least 2,048 points must fall within one frequency bin of the target
  at the reported time. For this splitter the expected frequency is
  `base + 0.75 × sample_rate − 0.058 × elapsed_seconds`. This tests whether
  the location survives. It does not require accurate drift estimation.
  The rule was developed on the first run. No noise-only or interference-only
  run matched. The small number of controls and fixed target track preclude
  a survey false-alarm estimate.

## Reproduce

First [build the client](client.md). Use fresh output directories so the
client cannot silently resume a previous run. The outputs are several
megabytes per seed. Expect numerical variation with compiler and CPU.

```sh
for seed in 2401 2402 2403 2404 2405; do
    python3 -m experiments.inject --seed "$seed"
done
for seed in 2406 2407 2408; do
    python3 -m experiments.inject --seed "$seed" --reference-signs --output out/signs
done
for seed in 2409 2410 2411; do
    python3 -m experiments.inject --seed "$seed" --nearby --output out/nearby
done
python3 -m experiments.retention out/inject/240[1-5]
python3 -m experiments.retention out/signs/240[6-8]
python3 -m experiments.retention out/nearby/2409 out/nearby/2410 out/nearby/2411
```

## Follow-up

We fixed the scoring rule before generating [16 new combinations of
frequency, strength and separation](offsets.md). The follow-up also tests
two possible record orders under the Voyager example's per-type limits.
An end-to-end test still needs multiple real backgrounds, a blind
false-alarm budget and downstream decisions to retain, reject or group
the reports.
