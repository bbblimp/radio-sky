# Would a moving beacon change frequency or position?

**Both are possible.** A change in range affects frequency. A
change in direction moves a source across the sky. A rapidly
orbiting transmitter could draw a curve in a frequency plot while
remaining inside one telescope beam for years.

## What is on the screen?

In a radio waterfall the axes are time and frequency. A sloping
line shows changing received frequency. A sky map instead uses
directions such as right ascension and declination. A single
dish records the combined signal in a region around its pointing.
Scanning the beam across a stationary source can create a short
rise and fall in power.

For a stable tone at 1.420 GHz, at speeds small compared with
light, take increasing distance as positive. The first-order
relations are

- Frequency offset ≈ −4,737 Hz × radial speed in km/s.
- Frequency drift ≈ −4.737 Hz/s × rate of change of radial speed in m/s².

Both include relative motion of receiver and source. A steady
recession of 30 km/s lowers the tone by about 142 kHz. The line
can stay horizontal. Without a known emitted frequency, that
offset alone cannot give the speed. Oscillator drift and deliberate
modulation can also mimic acceleration.

Earth's [mean orbital speed](https://nssdc.gsfc.nasa.gov/planetary/factsheet/earthfact.html)
is 29.78 km/s. Its projected contribution can therefore approach
141 kHz in either direction during a year. Two observations of the
same beacon could put it in different 9.77 kHz workunits. Earth's
rotation alone can give about 0.16 Hz/s of drift, or 1.07 Hz
during one 6.71 s segment. The direction and date matter.

The [published SETI@home search, section V.1](https://arxiv.org/html/2506.14718v1)
covered drift rates up to ±100 Hz/s, more finely inside ±50 Hz/s.
The [back end](https://arxiv.org/html/2506.14737v1) accounted for
receiver motion and considered both stable and varying frequencies
after that correction. Our [single-resolution prototype](refined-search.md)
covers just ±0.20 Hz/s, equivalent to about ±0.042 m/s² for a stable
tone. This limits the **change in radial speed** covered by the search.
The starting frequency can be anywhere inside the recorded band.

In [F74](switch.md), a 0.01 Hz/s error in the fitted slope changes
the end-to-end frequency difference by only 0.067 Hz in the shortest
burst. Our Fourier bins were 0.149 Hz apart. A loud, coherent signal
can be measured to a fraction of a bin. The comparison explains why
a short, weak burst can have a plausible frequency but an uncertain
slope. It does not identify the cause of each miss.

## How far could the source travel on the sky?

For a short, approximately straight passage the angle in radians
is transverse speed times elapsed time divided by distance, using
consistent units. Equivalently, annual motion in arcseconds is
speed in km/s divided by 4.74047 and distance in parsecs
([ESA astrometry](https://gea.esac.esa.int/archive/documentation/GDR3/Data_processing/chap_cu3ast/sec_cu3ast_intro/ssec_cu3ast_intro_tansforms.html)).
These examples hold the pointing fixed and omit parallax.

| Distance and relative sideways speed | Angle in one 107.37 s workunit | Annual proper motion for a stellar source |
| --- | ---: | ---: |
| 1 million km at 10 km/s | 221 arcsec | — |
| 1 astronomical unit at 30 km/s | 4.44 arcsec | — |
| 10 pc (32.6 light-years) at 30 km/s | 2.15 microarcsec | 0.633 arcsec |
| 100 pc at 30 km/s | 0.215 microarcsec | 0.063 arcsec |
| 10 pc at 1,000 km/s, hypothetical | 71.8 microarcsec | 21.1 arcsec |

For comparison, the [Arecibo ALFA half-power beam width](https://arxiv.org/html/2506.14737v1)
was about **180 arcseconds**. This describes the response at half
its maximum. A strong source seen across
multiple well-calibrated beams or scans can be located more precisely.
The telescope's pointing itself sometimes moved several degrees
during a [fast scan](pulse-window.md).

Distance matters enough to reverse intuitions about speed.
[Barnard's Star](https://www.esa.int/ga/articles/about-us/directorates/science/gaia/how-does-gaia-study-the-milky-way)
moves about 10.3 arcseconds a year. The pulsar
[B1508+55](https://arxiv.org/abs/astro-ph/0509031) moves across
our line of sight at about 1,083 km/s but is 2,370 pc away.
Its angular motion is only about 0.096 arcseconds a year.

With long baselines and repeat observations, radio astronomers can
measure much smaller shifts. [Dodson et al.](https://arxiv.org/abs/astro-ph/0302374)
used very long baseline interferometry over 6.8 years to measure
Vela's motion and annual parallax. Their measured components give
57.9 milliarcseconds per year. Across our [five June–July Parkes
dates](../results/parkes-visits.csv) that predicts just 4.4
milliarcseconds of proper motion over 28 days, before parallax.
Our folded pulse averages cannot independently measure this shift.

## What determines reception range?

Receiver sensitivity, transmitted power in our direction, bandwidth,
duration and beam alignment determine whether a signal is detectable.
At a fixed received flux threshold, doubling distance requires four
times the equivalent isotropically radiated power (EIRP). There is
no universal speed cutoff associated with a received power.

As a scale example, [SETI@home Table 8](https://arxiv.org/html/2506.14737v1)
estimates a candidate sensitivity of 3.5 × 10⁻²⁴ W/m² for a continuous
0.842–1.68 Hz signal stable in the Solar System barycentric frame,
with 50.67% sky coverage in that row. At 10 pc, multiplying that
flux by 4π times distance squared gives roughly **4.2 trillion watts
EIRP** in the signal. A directed antenna can produce that EIRP with
less transmitter power. This example is specific to the published
survey model. It cannot calibrate our synthetic bursts.

The [recorded 2.5 MHz band](https://arxiv.org/html/2506.14718v1)
does impose a limit for a *specified* frequency. A line starting
at band centre would reach a nominal edge at about 264 km/s of
radial motion. Other emitted frequencies give different limits.
No search can recover a line that never entered the recorded band.

## Can we check our own files?

In F74 each of the four PG headers contains 109 sampled telescope
directions. The closest two samples across different files are
**29.097° apart** (PG0009 and PG0395). These are different fields.
Our [synthetic repeat visits](third-visit.md) tested frequency
predictions and supply no evidence for a source moving across the sky.

A real cross-check would require overlapping sky coverage and
frequency coverage after correcting for observer motion. Use the
site, time and trial direction to calculate the
[barycentric correction](https://docs.astropy.org/en/stable/coordinates/velocities.html#radial-velocity-corrections).
Compare the signal with the expected beam response, simultaneous
beams and adjacent off-source scans. For a known nearby object
compare predicted direction and range rate from an ephemeris
such as [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html).
For a star, propagate its catalogue position, proper motion and
annual parallax to each visit. A convincing association should
predict another observation independently.

### Reproduce the pointing check

Use the [pinned PG files](fields.md#reproduce) and run from the
repository root. The header uses hours for right ascension and
degrees for declination. This compares sampled beam centres only.

```sh
python3 - <<'PY'
from itertools import combinations, product
from math import cos, sin, acos, degrees, radians
from xml.etree import ElementTree as ET
from experiments.dual_search import PG
from experiments.recordings import Recording

def pointings(key):
    h = Recording.load(key).header
    rows = ET.fromstring(h[h.index(b"<coords>"):h.index(b"</coords>")+9])
    return [(radians(15*float(p.findtext("ra"))), radians(float(p.findtext("dec"))))
            for p in rows.findall("coordinate_t")]

def angle(p, q):
    a, d = p
    b, e = q
    return degrees(acos(min(1, max(-1, sin(d)*sin(e)+cos(d)*cos(e)*cos(a-b)))))

sky = {k: pointings(k) for k in PG}
assert [len(sky[k]) for k in PG] == [109]*4
closest = min((min(angle(p, q) for p, q in product(sky[i], sky[j])), i, j)
              for i, j in combinations(PG, 2))
print(closest)
assert round(closest[0], 3) == 29.097
PY
```

[Return to the phase decision](checkpoint.md)
