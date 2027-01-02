"""F73. Audit the product types in the ten P595 collections without saving access links."""

import argparse
from hashlib import sha256
import io
import json
from pathlib import Path
from urllib.request import Request, urlopen
import warnings

from experiments.parkes_check import visits as selected_visits
from experiments.refinement_scores import emit

ROOT = Path("out/parkes-index")
BASE = "https://data.csiro.au/dap/ws/v2/collections"
SIZE = 63360
HEADER = ("collection", "file", "filename", "role", "obs_mode", "utc", "cal_method", "prefix_sha256")


def header(data):
    from astropy.io import fits
    from astropy.utils.exceptions import AstropyUserWarning
    if len(data) != SIZE:
        raise ValueError("Short header prefix")
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="File may have been truncated.*", category=AstropyUserWarning)
        with fits.open(io.BytesIO(data)) as hdus:
            h = hdus[0].header
            if h["PROJID"] != "P595":
                raise ValueError("Wrong observing project")
            method = str(hdus["HISTORY"].data[-1]["CAL_MTHD"]).strip()
            return h["OBS_MODE"], h["DATE-OBS"], method, sha256(data).hexdigest()


def inventory(download=False):
    visits = list(selected_visits())
    ROOT.mkdir(parents=True, exist_ok=True)
    for visit in visits:
        key = visit["collection"]
        base = f"{BASE}/{key}/data"
        if download:
            with urlopen(base, timeout=30) as stream:
                listing = json.load(stream)
        else:
            listing = json.loads(Path(f"out/parkes-{key}-list.json").read_text())
        if listing["id"] != "data:"+key:
            raise ValueError("Unexpected collection")
        for row in sorted(listing["file"], key=lambda r: r["id"]):
            name, file_id = row["filename"], str(row["id"])
            role = "selected" if file_id == visit["file"] else "other"
            values = ("",)*4
            if name.endswith((".cf", ".rf")):
                path = ROOT/(file_id+".prefix")
                if not path.exists():
                    path = Path("data/parkes-check")/path.name
                if download:
                    with urlopen(Request(base+"/"+file_id, headers={"Range": f"bytes=0-{SIZE-1}"}),
                                 timeout=30) as stream:
                        data = stream.read(SIZE)
                else:
                    with path.open("rb") as stream:
                        data = stream.read(SIZE)
                values = header(data)
            yield key, file_id, name, role, *values


def validate(rows):
    visits = list(selected_visits())
    if len({r["file"] for r in rows}) != len(rows) or {r["collection"] for r in rows} != {
            v["collection"] for v in visits}:
        raise ValueError("Repeated file or wrong collection")
    for visit in visits:
        items = [r for r in rows if r["collection"] == visit["collection"]]
        selected, = [r for r in items if r["role"] == "selected"]
        if (selected["file"], selected["utc"], selected["obs_mode"]) != (
                visit["file"], visit["utc"], "PSR"):
            raise ValueError("Observation identity changed")
        for r in items:
            kind = Path(r["filename"]).suffix
            if kind in (".rf", ".cf"):
                if r["obs_mode"] != {".rf": "PSR", ".cf": "CAL"}[kind] or len(r["prefix_sha256"]) != 64:
                    raise ValueError("Unexpected file type")
            elif kind not in (".sf", ".log"):
                raise ValueError("Unclassified product")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true")
    table = list(inventory(parser.parse_args().download))
    validate([dict(zip(HEADER, r)) for r in table])
    emit(HEADER, table)
