# PULSE@Parkes · draft technical question

**Subject — Frequency centres and phase scale for the eight-channel Vela profiles**

Hello PULSE@Parkes team,

Thank you for making these observations available. I am using the public
Vela profiles to learn how reliably a simple cross-correlation recovers pulse
delays. Could you confirm which frequency centres and phase-to-time conversion
apply to the `_b2.rf.8channels.txt` files?

For example, I matched `uwl_261210_221035_b2.rf.8channels.txt` to the
[10 December P595 observation](https://doi.org/10.25919/yhxm-6b17). The
[teaching plot](https://pulseatparkes.atnf.csiro.au/pulsardistance/measureTimes.php?psr=J0835-4510.uwl_261210_221035_b2.rf)
uses 1,348–1,460 MHz and 89.328 ms per rotation. With those axes I obtain
an apparent DM of 67.082 pc cm⁻³. On 112 individual channels in the archive
I get 67.735, with 0.002 pc cm⁻³ scatter across the four subintegrations.

If I instead assume eight equal groups within 1,344–1,472 MHz and the archive
time scale of 89.428 ms, the same teaching profiles give 67.734. This also
reduces the difference in four other observations. In December, correlating
the profiles outside the pulse also favours this grouping in the six middle
channels. The outer two are inconclusive. I may be overlooking a processing
step, particularly any dispersion correction during frequency averaging.

Is that grouping consistent with the conversion used for the student files,
or is there a better reference for interpreting their axes? A link to a
description of the conversion would be very helpful.

Did the conversion mask or downweight any of the outer 1 MHz channels
at the 128 MHz subband edges? In a separate check of the same observations,
the pulse profiles at 1,343.5 and 1,471.5 MHz consistently fell below my
correlation or timing criteria. Any guidance on interpreting the edge
channels would help me choose appropriate weights.

Thank you for your time.
