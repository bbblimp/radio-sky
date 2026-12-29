"""Inventory pulse_beams on unmodified examples, keeping results and configurations separate."""

from collections import Counter
import csv
import hashlib
from pathlib import Path
import re
import subprocess
import sys

from experiments.fg_trials import sources
from experiments.inject import unarmour
from experiments.recordings import tag

ROOT = Path("vendor/seti-boinc")
PIN = "5b28be211280b60d003c11c582568af25a358cd4"


def fingerprint(header, payload):
    bits = int(tag(header, b"bits_per_sample"))
    nbytes = int(tag(header, b"nsamples"))*bits//8
    data = unarmour(payload)[:nbytes].tobytes()
    # The two GBT examples have a two-byte shortfall. Hash stored bytes only.
    if len(data) != nbytes and not (bits == 4 and len(data) == nbytes-2):
        raise ValueError("Unexpected payload length")
    return hashlib.sha256(data).hexdigest()


def inventory():
    def git(*args):
        return subprocess.check_output(["git", "-C", ROOT, *args], text=True).strip()

    if git("rev-parse", "HEAD") != PIN or git("status", "--porcelain", "--untracked-files=no"):
        raise ValueError("Need the clean pinned upstream snapshot")
    counts = Counter()
    for name in git("ls-files", "*.sah", "*.wu", "*analysis_configs.xml").splitlines():
        path = ROOT/name
        with path.open("rb") as f:
            head = f.read(65536)
        values = re.findall(rb"<pulse_beams>([^<]+)</pulse_beams>", head)
        if path.suffix == ".xml":
            if not values and b"<dm_low>" in head:  # AstroPulse has its own search configuration.
                continue
            if len(values) != head.count(b"<analysis_config>") or path.stat().st_size > len(head):
                raise ValueError(f"Unexpected configuration layout in {path}")
            for b in values:
                counts["config", "analysis_configs.xml", "", float(b)] += 1
            continue
        if len(values) != 1 or b"</workunit_header>" not in head:
            raise ValueError(f"Unexpected header in {path}")
        label = re.search(rb"<name>([^<]+)", head)[1].decode()
        digest = ""
        if head.startswith(b"<workunit>"):
            kind = "input"
            header, rest = path.read_bytes().split(b"<data length=", 1)
            digest = fingerprint(header, rest.split(b">", 1)[1].split(b"</data>")[0])
        elif head.startswith(b"<result>"):
            kind = "result"
        else:
            raise ValueError(f"Unrecognised {path}")
        counts[kind, label, digest, float(values[0])] += 1
    for source in sources():
        counts["FG", source.key, fingerprint(source.header, source.payload),
               float(tag(source.header, b"pulse_beams"))] += 1
    return counts


if __name__ == "__main__":
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("kind", "name", "stored_sha256", "pulse_beams", "copies"))
    writer.writerows((*key, n) for key, n in sorted(inventory().items()))
