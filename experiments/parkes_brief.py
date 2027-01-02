"""Render the one-page P595 question from F39–40 and F73. Requires ReportLab."""

import csv
from datetime import datetime, timezone
import os
from pathlib import Path

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen.canvas import Canvas

W, H = A4
NAVY, SLATE, GREEN, ORANGE = "#112E43", "#455D6B", "#006E68", "#B8441B"


def read(name):
    with Path("results", name+".csv").open() as f:
        return [r for r in csv.DictReader(f) if r.get("alternate", "0") == "0"]


def series(records, source, method):
    data = [r for r in records if r["source"] == source and r["side"] == "high"]
    counts = []
    for d in range(17):
        section = [r for r in data if int(r["steps_in"]) == d]
        if len({(r["date"], r["band"]) for r in section}) != 105:
            raise ValueError("Incomplete series")
        counts.append(sum(int(r[method+"_detected"]) for r in section))
    return counts


def render(path):
    records, visits = read("edge-distance"), read("parkes-visits")[:10]
    weights, dm = read("parkes-weights"), read("parkes-dm")
    groups = sum(int(r["groups"]) for r in weights)
    if (groups != 1014 or len(dm) != 260 or
            any(int(r["nonuniform"]) or float(r["minimum"]) <= 0 for r in weights)
            or any(int(r["gained"])+int(r["lost"]) for r in dm)):
        raise ValueError("Revisit the weight and DM statements")
    example = {r["method"]: r["original"] for r in dm if r["file"] == "105088222"
               and r["side"] == "high" and r["steps_in"] == "0"}
    from experiments.parkes_average import paired, study
    data = study()
    base, edge, shifted = paired({key: v for (src, date, mode), table in data.items()
                                  if date == "all" and mode == "edges" for key, v in table.items()})
    if (len(base), len(edge), base-edge, shifted, {k[1] for k in edge-base}) != (97, 103, set(), set(), {14}):
        raise ValueError("Revisit the subband example")
    c = Canvas(str(path), pagesize=A4, invariant=True, pageCompression=1)
    c.setTitle("A question about subband edges in Parkes P595 profiles")
    c.setAuthor("Radio Sky | independent analysis")

    def label(x, y, s, size=10, colour=NAVY, bold=False, centre=False, url=None):
        face = "Helvetica-Bold" if bold else "Helvetica"
        width = c.stringWidth(s, face, size)
        left = x-width/2 if centre else x
        if left < 18 or left+width > W-18:
            raise ValueError(f"Text outside page margins: {s}")
        c.setFillColor(HexColor(colour))
        c.setFont(face, size)
        c.drawString(left, H-y, s)
        if url:
            c.linkURL(url, (left, H-y-2, left+width, H-y+size), relative=0)

    def line(x, y, end, bottom, colour="#C9D8DA", width=.6):
        c.setStrokeColor(HexColor(colour))
        c.setLineWidth(width)
        c.line(x, H-y, end, H-bottom)

    def paragraph(y, lines):
        for i, s in enumerate(lines):
            label(39, y+14*i, s, 10.3)

    label(39, 40, "RADIO SKY     /     INDEPENDENT ANALYSIS", 9, GREEN, True)
    label(396, 40, "TECHNICAL QUESTION     /     02 JAN 2027", 8, SLATE, True)
    line(39, 52, W-39, 52)
    label(39, 85, "Which edge channels should we keep?", 23, NAVY, True)
    paragraph(110, [
        "Before averaging the 2026 P595 UWL folded profiles from Murriyang, should we apply a separate",
        "mask near the 128 MHz subband boundaries in addition to DAT_WTS? A pointer to the appropriate",
        "processing notes or a recommended channel selection for these files would help.",
    ])
    label(39, 176, "Pulse profile matches near the upper edge", 15, NAVY, True)
    label(39, 196, "Each point counts matches in 21 subbands on five dates per pulsar, out of 105 comparisons.", 10, SLATE)
    for x, title, colour in ((40, "Channel near the upper edge", ORANGE),
                             (265, "Interior channel equally far from the reference", GREEN)):
        line(x, 217, x+17, 217, colour, 2.3)
        label(x+24, 220, title, 9.5, colour, True)
    for j, (source, name) in enumerate((("J0835-4510", "Vela   /   J0835-4510"), ("J1644-4559", "J1644-4559"))):
        x = 57+j*269
        label(x, 250, name, 11, NAVY, True)
        for n in (0, 20, 40, 60):
            y = 384-1.8*n
            line(x, y, x+218, y)
            label(x-13, y+3, str(n), 8.5, SLATE, centre=True)
        for d in (0, 4, 8, 12, 16):
            label(x+d*218/16, 399, str(d), 8.5, SLATE, centre=True)
        for method, colour in (("interior", GREEN), ("edge", ORANGE)):
            values = series(records, source, method)
            points = [(x+i*218/16, 384-1.8*n) for i, n in enumerate(values)]
            for prev, curr in zip(points, points[1:]):
                line(*prev, *curr, colour, 1.8)
            c.setFillColor(HexColor(colour))
            for a, b in points:
                c.circle(a, H-b, 2.1, stroke=0, fill=1)
            label(x+109, 422 if method == "edge" else 438,
                  f"{'Outermost channel' if method == 'edge' else 'Paired interior'}    {values[0]} / 105",
                  10, colour, True, centre=True)
    label(W/2, 460, "Horizontal axis in MHz inward from the outermost channel centre", 9.5, SLATE, centre=True)
    line(39, 477, W-39, 477)
    label(39, 502, "Does this affect the average?", 14, NAVY, True)
    paragraph(522, [
        f"DAT_WTS was constant across 128 channels in each of {groups:,} usable row and subband combinations.",
        "After aligning with the file DM, we compared the mean of channels 56–71 to the other 112 at zero lag.",
        f"Omitting five channels at each edge raised matches from {len(base)} to {len(edge)} of 210, all gains in 2496–2624 MHz.",
        "Could you point us to the recommended calibration or interference masks for this band in P595?",
    ])
    label(39, 596, "How to check the figure", 14, NAVY, True)
    paragraph(616, [
        "In uwl_261209_044510.rf, compare channels 127 and 65 with channel 96 in each tested subband.",
        "Indices start at zero. Use subbands 0–2 and 8–25 from 704 MHz. Of the first four SUBINT rows,",
        "keep those lasting at least 10 s. Restore and sum AA and BB. For both tests require correlation",
        "of 0.8 or higher in a strict majority of rows. For the figure, allow a lag error up to 4 of 1,024 bins.",
        f"Channel 127 matched in {example['edge']}/21 subbands and channel 65 in {example['interior']}/21. At d MHz inward the indices are",
        "127 minus d and 65 plus d. Dispersion measures in pc/cm³ are 67.7 for Vela and 478.8 for J1644-4559.",
    ])
    line(39, 709, W-39, 709)
    label(39, 728, "DATA AND CREDIT    /    CLICK A COLLECTION ID TO OPEN ITS RECORD", 8.4, GREEN, True)
    label(39, 744, "Hobbs, Hollow, Dai, Zic and colleagues, CSIRO Data Collection, P595, 2026, v1. Derived counts and plot.", 9, SLATE)
    for j, r in enumerate(visits):
        label(39+(j%5)*105, 761+(j//5)*15, f"{r['utc'][5:10]}   /   {r['collection']}",
              9, GREEN, True, url="https://doi.org/"+r["doi"])
    label(39, 797, "Dates are UTC (month-day). Files accessed 29 December 2026. Data licensed under", 8.7, SLATE)
    label(370, 797, "CC BY 4.0", 8.7, GREEN, True, url="https://creativecommons.org/licenses/by/4.0/")
    c.showPage()
    c.save()


if __name__ == "__main__":
    # Keep PDF metadata reproducible with the date of the question.
    os.environ["SOURCE_DATE_EPOCH"] = str(int(datetime(2027, 1, 2, tzinfo=timezone.utc).timestamp()))
    render("out/parkes-edge-question.pdf")
