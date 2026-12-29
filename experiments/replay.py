"""Replay the Voyager data channel or the supplied reference workunit locally."""

import argparse
from collections import Counter
from pathlib import Path
import re
import subprocess

from experiments.voyager import ROOT

CLIENT = Path("out/build/seti_boinc").resolve()
RECORD = re.compile(rb"<(gaussian|spike|triplet|pulse|autocorr)>.*?</\1>", re.S)
FIELD = re.compile(rb"<(\w+)>([^<>]+)</\1>")


def records(data):
    return [m[0] for m in RECORD.finditer(data)]


def fields(record):
    return dict(FIELD.findall(record))


def compare(expected, observed):
    if not observed or len(expected) != len(observed):
        raise ValueError("Missing detections or unequal record counts")
    changes = Counter()
    max_abs = {}
    identical = 0
    for a, b in zip(expected, observed):
        if a == b:
            identical += 1
            continue
        if a.splitlines()[0] != b.splitlines()[0]:
            raise ValueError("Detection types differ")
        x, y = fields(a), fields(b)
        if x.keys() != y.keys():
            raise ValueError("Record fields differ")
        for k in x:
            if x[k] != y[k]:
                name = k.decode()
                changes[name] += 1
                max_abs[name] = max(max_abs.get(name, 0), abs(float(x[k]) - float(y[k])))
        if FIELD.sub(b"", a) != FIELD.sub(b"", b):
            changes["other bytes"] += 1
    return identical, dict(changes), max_abs


def check(path, cap):
    observed = records(path.read_bytes())
    if len(observed) != cap:
        raise ValueError(f"Expected {cap} records, got {len(observed)}")
    suffix = "result" if cap == 30 else "unlimited_result"
    with (ROOT / f"voyager_data_channel_{suffix}.sah").open("rb") as source:
        expected = records(source.read(8 * 1024**2))[:cap]
    zero = sum(float(fields(record)[b"chirp_rate"]) == 0 for record in observed)
    print(cap, "records,", zero, "zero drift. Exact, fields changed, max absolute differences:")
    print(compare(expected, observed))


def check_reference(directory):
    """Compare the original reference workunit after a full run."""
    if (directory / "work_unit.sah").read_bytes() != (ROOT / "reference_work_unit.sah").read_bytes():
        raise ValueError("Unexpected reference workunit")
    if (directory / "boinc_finish_called").read_text().strip() != "0":
        raise ValueError("Reference run failed")
    expected = records((ROOT / "reference_result_unit.sah").read_bytes())
    observed = records((directory / "result.sah").read_bytes())
    print(len(observed), "records. Exact, fields changed, max absolute differences:")
    print(compare(expected, observed))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("out/replay"))
    parser.add_argument("--reference", action="store_true",
                        help="Run the upstream reference workunit instead (allow tens of minutes)")
    args = parser.parse_args()
    if args.reference:
        directory = args.output / "reference"
        directory.mkdir(parents=True, exist_ok=False)
        (directory / "work_unit.sah").write_bytes((ROOT / "reference_work_unit.sah").read_bytes())
        subprocess.run([CLIENT, "-standalone", "-v", "0"], cwd=directory, check=True)
        check_reference(directory)
        return
    template = (ROOT / "voyager_data_channel_wu.sah").read_bytes()
    if template.count(b"<max_signals>30</max_signals>") != 1:
        raise ValueError("Unexpected workunit header")
    for cap in (30, 10000):
        directory = args.output / str(cap)
        directory.mkdir(parents=True, exist_ok=False)
        unit = template.replace(b"<max_signals>30</max_signals>",
                                f"<max_signals>{cap}</max_signals>".encode())
        (directory / "work_unit.sah").write_bytes(unit)
        subprocess.run([CLIENT, "-standalone", "-v", "0"], cwd=directory, check=True, timeout=300)
        check(directory / "result.sah", cap)


if __name__ == "__main__":
    main()
