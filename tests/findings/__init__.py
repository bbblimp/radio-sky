"""Small local evidence shared by individually runnable finding checks."""
import csv
import json
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[2] / "results"


def rows(name):
    with (RESULTS / (name+".csv")).open() as stream:
        return list(csv.DictReader(stream))


def baseline(name):
    return json.loads((RESULTS/"baselines.json").read_text())[name]
