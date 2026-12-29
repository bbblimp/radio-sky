"""Isolate pulse FFT eligibility on a copy of the pinned v8 planner."""
from pathlib import Path
import hashlib

SOURCE = Path("vendor/seti-boinc/client/chirpfft.cpp")
DEST = Path("out/pulse-plan/chirpfft.cpp")
DIGEST = "959056f8a0590553ec0a8b236d3aef14b3db365019a6b9f7c192efc4fe52e84c"

if __name__ == "__main__":
    raw = SOURCE.read_bytes()
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unexpected upstream chirpfft.cpp")
    # Leave the drift grid (CalcChirpSteps) unchanged in this comparison.
    planner, marker, rest = raw.decode("latin-1").partition("void CalcChirpSteps(")
    anchor = "  long MinPulseFFTLen="
    if planner.count(anchor) != 1 or not marker:
        raise ValueError("Unknown planner layout")
    for term, count in (("BeamsPerWU*swi.analysis_cfg.pulse_beams", 1),
                        ("swi.analysis_cfg.pulse_beams*BeamsPerWU", 2)):
        if planner.count(term) != count:
            raise ValueError("Unexpected pulse window expression")
        planner = planner.replace(term, "windows")
    planner = planner.replace(anchor, """
  const double windows = std::max(1.0, BeamsPerWU / swi.analysis_cfg.pulse_beams);
  fprintf(stderr, "Radio Sky pulse window plan: %.9f windows per workunit.\\n", windows);
""" + anchor)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    DEST.write_bytes((planner+marker+rest).encode("latin-1"))
