# Could a pulsar mask a weaker signal?

**Yes, in two different ways.** A periodic increase in background power
makes a coincident weak signal harder to detect. Separately, a bright
periodic source can use up the client's report budget before the search
gets to that signal. A clock could also help us find it when we know
which parts of a recording to combine.

Our [follow-up on recorded backgrounds](pulse-blocks.md) supplies only
the period. It checks unknown starting phase, a mistimed clock, missing
rotations and reports displaced from the true frequency.

A transmitter could use a pulsar for timing anywhere it can see the
pulsar. That alone does not place both signals in our telescope beam
or line up their arrivals. A real search would need an ephemeris, a
consistent time standard, barycentric corrections, a dispersion model
and allowance for unknown paths, phase offsets, rotation and orbital
drift. Scintillation and variable pulse shapes complicate any template.
See [NRAO's pulsar timing discussion](https://www.cv.nrao.edu/~sransom/web/Ch6.html).
These tests cannot distinguish purposeful timing from natural variability.

## F08 · What did the stock client return?

We generated **all** voltages synthetically using the Voyager data-channel
header and four-bit encoding. Each of three seeds gives 1,048,576 complex
samples at 11,444.091796875 Hz. A noise-like pulse adds independent voltage
with 1.2 times the background standard deviation for one eighth of each
89.43 ms cycle. This is an idealised Vela-like period. We added equal-energy
tones before quantisation, gated on the pulse, half a cycle later, or on
continuously. The frequency offset is 2,351.69 Hz and the complex sample
drift is +0.058 Hz/s. Each case uses one peak per spectrum and the short
drift search in the [lab study](lab.md).

| Target condition | Stock cap 30 | Stock completed search | Lab spread after count check |
| --- | ---: | ---: | ---: |
| Gated tone alone | 2/3 | 3/3 | 3/3 |
| Aligned with pulse | 0/3 | 1/3 | 1/3 |
| Half a cycle later | 0/3 | 3/3 | 3/3 |
| Continuous with pulses present | 0/3 | 3/3 | 3/3 |

The [lab runs](../results/client-lab.csv) retain all three gated tones in the absence of pulses.
The [stock records](../results/pulse-clock.csv) show exactly 30 pulse
reports and an overflow for **all nine** short superpositions. With only
the pulse train, completed runs produced 145, 136 and 146 pulse reports,
of which 126, 122 and 125 were within 1% of the injected period. No
tone matched in the pulse-only controls. The noise controls produced no
reports. The stock cap preserved the early detections and stopped the
search. Later radio-frequency interference rejection and multiplet
ranking are separate decisions. We have not replayed those steps.
See the [published detector description](https://arxiv.org/html/2506.14718v1).

Even without the cap two aligned targets remained missing. Changing report
order cannot recover a peak the detector never reported. Three noise
seeds demonstrate the mechanism but are too few for a sensitivity curve.

The [later F25 test](drift.md) isolates one published interference rule
on a separate set of continuous-tone injections. The [Vela return visits](returns.md)
test repeated recovery of a real pulse profile.

## F09 · Could using the clock help?

This is a separate Python simulation. We assume perfectly matched carrier
drift, known noise variance and independent complex Gaussian sums for 16
frequency channels, eight time blocks and eight phase bins. The bright bin
has variance 2.44, the others 1. Each target has total energy 16. We require
the correct winning frequency and a score above threshold. Each method
calibrates its maximum over all tested channels and phases on 30,000 noise
trials, then checks new noise. The target cases share noise and location.

In the [first simulation](../results/clock-search.csv), taking the strongest
phase recovered 28.24% of aligned tones versus 3.43% using the whole record.
A timing error accumulating one cycle over the recording reduced the
phase result to 0.24%. Phase selection alone also lost most continuous tones.

We then combined both searches, taking the larger of the whole-record
power and maximum phase power minus ln(8). We recalibrated that maximum
and used a [new seed](../results/combined-clock.csv) for all three splits.

| Outcome per 30,000 trials | Whole record | Combined | Gained | Lost |
| --- | ---: | ---: | ---: | ---: |
| Aligned | 980 | 6,935 | 6,078 | 123 |
| Half a cycle later | 980 | 26,625 | 25,652 | 7 |
| Continuous | 27,780 | 27,004 | 12 | 788 |
| False alarms on fresh noise | 260 | 280 | 150 | 130 |

The combined search helped short, periodic signals at a cost to continuous
ones. These are roughly 1% false alarms **per simulated search**. A real
search over more periods, sky positions, dispersions and drifts needs a
new calibration on independent observing time.

## F10 · Would another pass reveal the source?

Sometimes. No literal occultation is needed. A strong signal elsewhere
in the same workunit, including one entering through a sidelobe, can
consume reports. Removing one added steady tone while keeping the same
[recorded backgrounds](fields.md) brought a weak target back into the
first 30 in four of six cases. Both Voyager subbands still missed it.
This is a controlled comparison on the same samples. It supplies no new visits.

The [SETI@home analysis, §VII.4.9](https://arxiv.org/html/2506.14737v1)
reports at least two visits over 97% of the Arecibo sky and a median of
13 observations per pixel. Its multiplets require compatible detections.
Our additional diagnostic counts successes on **distinct visits**.

The [repeat model](../results/revisits.csv) starts with one blocked visit.
At each return, retain the previous interference state with probability
p, otherwise redraw it with a 20% chance of blockage. A clear visit has
80% sensitivity when the source is active. After 12 further visits with
10% independent source duty, the chance of at least one recovery is
54.78% for p = 0, 26.53% for p = 0.9 and zero for permanent blockage.
The corresponding chances of at least two successes are 17.68%, 7.26%
and zero. These are illustrative assumptions. For an actual test, match
the sky footprint and usable band across epochs, correct frequency for
motion, check beam response and interference, and include non-detections.

## Reproduce

The simulations and revisit model need only NumPy and the committed
field table. The first command additionally needs the [stock v8 build](client.md),
GNU time and a fresh output directory. Drop `--run` to score existing runs.

```sh
python3 -m experiments.pulse_clock --run --jobs 3 > out/pulse-clock.csv
python3 -m experiments.clock_search > out/clock-search.csv
python3 -m experiments.clock_search --combined > out/combined-clock.csv
python3 -m experiments.revisits > out/revisits.csv
```

See [pulse generation](../experiments/pulse_clock.py), [trial statistics](../experiments/clock_search.py)
and [visit model](../experiments/revisits.py).
