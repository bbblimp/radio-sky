"""Draw the follow-up from the two published client score tables."""

from pathlib import Path
import csv


def render(tables):
    white, quiet, good, miss = "#eff8ff", "#b2cbdc", "#65e2ce", "#ffc47c"
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1040 544" role="img">',
             '<title>Matching reports for six weak tones on recorded Voyager backgrounds</title>',
             '<rect width="1040" height="544" rx="12" fill="#102438"/>',
             '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, label, size=15, fill=white, anchor="start"):
        items.append(f'<text x="{x}" y="{y}" fill="{fill}" font-size="{size}" '
                     f'text-anchor="{anchor}">{label}</text>')

    text(28, 40, "Where does a weak signal disappear?", 25)
    text(28, 71, "Each row tracks one injected tone. Numbers count matching reports at each step.", 16, quiet)
    names = {"carrier": "Carrier", "data_channel": "Data channel"}
    text(28, 146, "Voyager band", 14, quiet)
    text(183, 146, "Offset (Hz)", 14, quiet)
    for j, peaks in enumerate((4, 8)):
        centre = 462 + 373*j
        text(centre, 112, f"Up to {peaks} peaks per spectrum", 17, white, "middle")
        for i, name in enumerate(("Alone", "Crowded", "Keep 30", "Final")):
            text(centre + (i-1.5)*87, 146, name, 14, quiet, "middle")
        rows = tables[peaks]
        for r, row in enumerate(d for d in rows if d["case"] == "target"):
            y = 181 + 45*r + (10 if r >= 3 else 0)
            if j == 0:
                text(28, y+5, names[row["source"]])
                text(265, y+5, f'{float(row["offset_hz"]):,.1f}', 15, white, "end")
            control, alone = [next(d for d in rows if d["seed"] == row["seed"] and d["case"] == c)
                              for c in ("control", "target_only")]
            assert int(control["matches"]) == 0
            values = [alone["matches"], row["matches"], row["diverse10"], row["filtered_grouped"]]
            for i, value in enumerate(values):
                x = centre + (i-1.5)*87
                colour = good if int(value) else miss
                background = "#163e4d" if int(value) else "#453934"
                items.append(f'<rect x="{x-40}" y="{y-18}" width="80" height="36" rx="5" '
                             f'fill="{background}"/>')
                text(x, y+6, value, 17, colour, "middle")
    text(28, 465, "Alone includes the recorded background. Crowded adds three drifting tones.", 15, quiet)
    text(28, 491, "Keep 30 spreads reports across frequencies. Final applies the simulated eight-spike limit.", 15, quiet)
    text(28, 518, "Radio Sky   /   SETI@home v8   •   Green Bank, 19 Sep 2016   •   Six injections on two simultaneous subbands", 13, quiet)
    return "\n".join(items + ["</g></svg>", ""])


if __name__ == "__main__":
    tables = {}
    for peaks, file in [(4, "priority.csv"), (8, "priority8.csv")]:
        with (Path("results")/file).open() as source:
            tables[peaks] = list(csv.DictReader(source))
    Path("results/field-stages.svg").write_text(render(tables), encoding="utf-8")
