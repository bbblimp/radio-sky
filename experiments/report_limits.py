"""Trace a specific 2012 source copy's pre-write comparisons without running it."""

import argparse
import hashlib
import operator
from pathlib import Path
import re
from urllib.request import urlopen

REVISION = "2fd153d0e736142bebd3fa7539cd1fa6d5ea79a0"
URL = f"https://raw.githubusercontent.com/asimonov-im/seti_boinc/{REVISION}/client/analyzeReport.cpp"
DIGEST = "0202fb0bea1fb30361c1870eafeb642225b4d796b1d87824d0e5bc57e9da5aa8"
GUARD = re.compile(
    r"if\s*\(signal_count\s*(>=?)\s*swi\.analysis_cfg\.max_signals\)\s*\{\s*"
    r'SETIERROR\(RESULT_OVERFLOW,\s*"in (\w+)"\);'
)
COMPARE = {">": operator.gt, ">=": operator.ge}


def guards(source):
    matches = [(source.count("\n", 0, m.start()) + 1, m[2], m[1])
               for m in GUARD.finditer(source)]
    if len(matches) != 4:
        raise ValueError("Expected four matching guard expressions")
    return matches


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Retrieve the pinned source if missing")
    args = parser.parse_args()
    path = Path("vendor/analyzeReport.cpp")
    if path.exists():
        raw = path.read_bytes()
    elif args.download:
        with urlopen(URL, timeout=45) as response:
            raw = response.read(100_000)
    else:
        parser.error("Use --download or supply vendor/analyzeReport.cpp")
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError("Unrecognised revision or line endings")
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as out:
            out.write(raw)
    print("Overflow condition for count = limit - 1, limit, limit + 1")
    for line, name, op in guards(raw.decode("utf-8")):
        print(line, name, op, [COMPARE[op](delta, 0) for delta in (-1, 0, 1)])


if __name__ == "__main__":
    main()
