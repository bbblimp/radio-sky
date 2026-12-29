"""Read the six new sign streams in the older Lunatics testWUs.zip archive."""

from hashlib import sha256
from pathlib import Path
import re
from zipfile import ZipFile

from experiments.drift_search import N, PG, SAMPLE_RATE
from experiments.fg_trials import sources, symbols
from experiments.inject import TEMPLATE, armour, unarmour
from experiments.recordings import Recording, tag
from experiments.refinement_scores import emit

ARCHIVE = Path("data/lunatics/testWUs.zip")
DIGEST = "18f958e9dda937dcac306bb7fb7ca6b3344f5fbb106b2426087348164a887679"
KEYS = tuple(f"TW{i}" for i in range(1, 7))


def canonical(payload, extra):
    """Ignore bytes beyond nsamples, including nonzero encoder padding."""
    raw = unarmour(payload)
    if len(raw) != N//4 + extra:
        raise ValueError("Changed decoded length")
    result = armour(raw[:N//4])
    if symbols(result) != symbols(payload):
        raise ValueError("Changed sign sequence")
    return result


def entries():
    if sha256(ARCHIVE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected testWUs.zip")
    old = sources() + [Recording.load(k) for k in PG]
    reference = TEMPLATE.read_bytes().split(b"<data length=")[1].split(b">", 1)[1].split(b"</data>")[0]
    seen = {symbols(s.payload) for s in old} | {symbols(reference)}
    with ZipFile(ARCHIVE) as z:
        for i in range(1, 8):
            name = f"testWU-{i}"
            if z.getinfo(name).file_size > 400000:
                raise ValueError(name)
            head, body = z.read(name).replace(b"\r\n", b"\n").split(b"<data length=")
            length, body = body.split(b">", 1)
            payload, end = body.split(b"</data>")
            if (len(payload) != int(length.split()[0]) or end.strip() != b"</workunit>"
                    or int(tag(head, b"nsamples")) != N or tag(head, b"bits_per_sample") != b"2"):
                raise ValueError(f"Unexpected header {name}")
            extra = 7682 if i == 4 else 2
            src = Recording(f"TW{i}", head, canonical(payload, extra), 2,
                            float(tag(head, b"base")), float(tag(head, b"sample_rate")),
                            float(tag(head, b"time_recorded_jd")))
            digest = symbols(src.payload)
            if i == 7:
                if digest != symbols(reference):
                    raise ValueError("Expected the reference signs in TW7")
            else:
                if (digest in seen or src.rate != SAMPLE_RATE or
                        any(abs(src.jd-s.jd)*86400 < N/src.rate for s in old)):
                    raise ValueError(f"Repeated data, rate change or time overlap {name}")
                seen.add(digest)
                old.append(src)
            yield src, extra, digest


def streams():
    return [s for s, _, _ in entries() if s.key in KEYS]


def manifest():
    for s, extra, digest in entries():
        yield (s.key, re.search(rb"<name>([^<]+)", s.header)[1].decode(),
               tag(s.header, b"time_recorded").decode(), s.jd, s.base, s.rate, N, extra,
               digest, "use" if s.key in KEYS else "reference")


if __name__ == "__main__":
    emit(("source", "name", "time", "jd", "base_hz", "rate_hz", "samples",
          "unused_bytes", "symbols_sha256", "decision"), manifest())
