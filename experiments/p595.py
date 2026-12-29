"""Read the first four SUBINT rows of five pinned public P595 observations."""

import argparse
import hashlib
import warnings
from pathlib import Path
from urllib.request import Request, urlopen

import numpy as np

from experiments.dispersion import fit
from experiments.vela import delays

LENGTH = 63360 + 4 * 27409508
OBS = {
    79748: (105091082, "2026-12-10T22:10:35",
            "2ad78f95636c357b575310aa934c61c644ace7df9881f66cb77b16fb9a90453e"),
    78414: (103803052, "2026-09-18T02:26:58",
            "c86a28ee61730a567f31d20f1d4f88e64b493bc886cce9f69b2c31e5df062cb9"),
    77142: (102946147, "2026-08-27T02:41:55",
            "7a746f49c9f2748d86e7c444daab832a3d8b35010e5d6db53fb127192f33df88"),
    76652: (102502690, "2026-08-06T04:31:16",
            "d3fa9c3524062b73729c0e13dcd957030a173b0c60de83d4fab77e19094c9c85"),
    76509: (102472471, "2026-07-29T05:48:42",
            "f4ab4fb27eda92caaa601b61ab5bd0e124ed8a46e81b19b87cde1157592fd2af"),
}


def prefix(collection, download):
    file_id, _, digest = OBS[collection]
    path = Path(f"data/p595/{collection}.prefix")
    return verified_prefix(path, collection, file_id, digest, LENGTH, download)


def verified_prefix(path, collection, file_id, digest, length, download):
    if download and not path.exists():
        url = f"https://data.csiro.au/dap/ws/v2/collections/{collection}/data/{file_id}"
        with urlopen(Request(url, headers={"Range": f"bytes=0-{length-1}"}), timeout=120) as source:
            data = source.read(length)
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Unexpected PSRFITS prefix")
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as target:
            target.write(data)
    if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Input mismatch for {path}")
    return path


def read_rows(collection, download):
    return profiles(prefix(collection, download), "J0835-4510", OBS[collection][1])


def profiles(path, source, utc):
    from astropy.io import fits
    from astropy.utils.exceptions import AstropyUserWarning

    # The range deliberately ends at a row boundary. Never access the full data HDU.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="File may have been truncated.*",
                                category=AstropyUserWarning)
        with fits.open(path) as hdus:
            hdr = hdus[0].header
            if (hdr["SRC_NAME"], hdr["PROJID"], hdr["DATE-OBS"]) != (
                    source, "P595", utc):
                raise ValueError("Observation mismatch")
            sub = hdus["SUBINT"]
            history = hdus["HISTORY"].data[-1]
            if (sub.header["NBIN"], sub.header["NCHAN"]) != (1024, 3328):
                raise ValueError("Unexpected phase or channel grid")
            if sub.header["POL_TYPE"] != "AABBCRCI" or history["DEDISP"] != 0:
                raise ValueError("Unexpected polarisation or dedispersion state")
            offset = sub.fileinfo()["datLoc"]
            dtype = sub.columns.dtype.newbyteorder(">")
            if offset + 4*dtype.itemsize != path.stat().st_size or dtype.itemsize != sub.header["NAXIS1"]:
                raise ValueError("Wrong row layout")
            rows = np.memmap(path, mode="r", offset=offset, dtype=dtype, shape=(4,))
            return rows, float(history["TBIN"]), sub.header["NAXIS2"]


def measure(row, dt, ref=1404.5, threshold=0.80):
    f = row["DAT_FREQ"]
    good = (f >= 1348) & (f < 1460) & (row["DAT_WTS"] > 0)
    channels = np.flatnonzero(good)
    reference, = np.flatnonzero(f[good] == ref)
    def scale(key):
        return row[key].reshape(4, -1)[:2, channels, None]
    power = row["DATA"][:2, channels].astype(float)*scale("DAT_SCL") + scale("DAT_OFFS")
    lag, score = delays(power.sum(axis=0), reference)
    keep = score >= threshold
    if keep.sum() < 64 or np.ptp(lag[keep]) >= 512:
        raise ValueError("Insufficient channels or possible phase wrap")
    dm, residual = fit(lag[keep], f[good][keep], dt)
    return dm, residual, keep.sum()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--download", action="store_true", help="Fetch five 110 MB file prefixes")
    args = parser.parse_args()
    for collection in OBS:
        rows, dt, total = read_rows(collection, args.download)
        print(f"{collection}: first 4 of {total} rows, period {dt*1024*1000:.5f} ms")
        rows = rows[rows["TSUBINT"] >= 10]
        print("  durations (s)", rows["TSUBINT"].round(2))
        for ref, threshold in [(1404.5, 0.8), (1380.5, 0.8), (1404.5, 0.85)]:
            dm, residual, n = np.array([measure(row, dt, ref, threshold) for row in rows]).T
            print(f"  ref {ref}, cut {threshold}: DM {dm.round(4)} mean {dm.mean():.4f}, "
                  f"row SD {dm.std(ddof=1):.4f}, channels {n.astype(int)}, "
                  f"RMS bins {residual.round(3)}")


if __name__ == "__main__":
    main()
