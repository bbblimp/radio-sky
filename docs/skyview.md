# SkyView and the radio environment

[H2Use's original SkyView concept](https://h2use.com/portfolio/skyview-the-radio-telescope/)
proposes a mobile hydrogen airship with two hulls, a large radio-reflective
dish suspended between them and observations at altitudes up to 5 km.
Mobility could give access to remote observing sites. The altitude benefit
is a separate question, and the answer may depend on the observing band.

The following studies are proposals. The concept altitude is not an operating
specification for the current airship in the sibling `assets` repository.

## What would make the view better?

**First vary location, then height.** On a smooth spherical Earth the straight
line to the horizon is √(2Rh + h²), with R = 6,371 km and h in km.

| Height above ideal surface | Geometric horizon |
| ---: | ---: |
| 2 m | 5 km |
| 100 m | 36 km |
| 1 km | 113 km |
| 5 km | 252 km |

At 5 km a receiver may see transmitters hidden from a ground antenna by terrain
or Earth curvature. These distances are geometry only. They omit transmitter
height, terrain, refraction, antenna response and received power. A quiet valley
could outperform an airborne site in one band while losing in another.
Measure atmospheric noise and terrestrial interference separately.

**Use motion as a diagnostic.** Around 1.42 GHz, 1 m/s of line-of-sight velocity
changes a celestial tone by about 4.74 Hz in magnitude (f × v / c).
A constant velocity shifts a tone. Changing velocity can smear it.
An onboard clock spur may stay fixed in receiver coordinates while a sky signal
follows the projected motion. A ground emitter has its own direction and can
also shift. Test these hypotheses with recorded trajectories, clock stability
measurements and a simultaneous ground reference. Motion alone cannot establish
the origin. See [NRAO on spectral lines and Doppler conventions](https://www.cv.nrao.edu/~sransom/web/Ch7.html).

## From a home-built receiver to a feasibility decision

1. **Bench.** Record a terminated receiver, then an antenna. Compare local
   spectra with the payload computer, power converters, telemetry and propulsion
   electronics characterised individually on the ground. Log clock, gain,
   temperature and configuration. Preserve a record of contaminated channels.
2. **Backyard.** Try a small receive-only 21 cm instrument. Repeat a drift scan
   through the Galactic plane and a comparison field. Check that the spectrum
   follows sky position on a second day. Use a calibrated reference and repeat
   with the same hardware at a remote site.
3. **Elevation comparison.** Begin with simultaneous ground stations at low
   and high terrain. Cross-calibrate side by side, swap receivers and repeat.
   Record time, coordinates, height, pointing, bandwidth, gain and weather.
   Terrain comparisons confound location with elevation. A later paired
   ground/air experiment would need time-synchronised velocity, attitude,
   payload state and a separate engineering and flight review.
4. **Suspended reflector.** Model differential hull motion, reflector shape,
   feed displacement, hull blockage, pointing jitter, mass, drag and power.
   Measure gain and beam shape on a ground prototype under representative
   deflections before scaling. Pass verified requirements to the airship project.

Use a common interference mask rule across sites. Report fraction of clean
time-frequency cells, calibrated noise in those cells, repeatability of the
hydrogen profile and recovery of weak synthetic signals at equal false-alarm
rates. Compare against a portable ground installation at the same remote site.
If altitude adds interference, a mobile RFI survey could still identify useful
ground sites. A survey and an astronomical observation have different goals.
