"""F42. One crossing in frequency and the full set of matched controls."""

from experiments.refinement_scores import read, RESULTS
from experiments.track_inputs import HALF, WIDTH


def render(rows):
    group = [r for r in rows if r["source"].startswith("FG") and r["energy"] == "4096"
             and abs(int(r["bend"])) == 16]
    tests = [r for r in group if r["case"] == "cross0"]
    controls = [r for r in group if r["case"] == "bright"]
    if len(tests) != 60 or len(controls) != 60:
        raise ValueError("Incomplete comparison")
    r = tests[0]
    if (r["source"], r["placement"], r["fit_positive"]) != ("FG00091", "0", "1"):
        raise ValueError("Check example selection")
    paper, quiet, grid = "#f4faff", "#c4d7e2", "#39536b"
    orange, teal, blue = "#ffb36a", "#66e0c3", "#81b6f8"
    items = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1100 525" role="img">',
             '<title>Following a curved neighbour through a frequency crossing</title>',
             '<desc>One example on the left. At right, weak recoveries and unwanted second '
             'reports on bright-only controls across sixty placements per method.</desc>',
             '<rect width="1100" height="525" rx="12" fill="#102438"/>',
             '<g font-family="DejaVu Sans, sans-serif">']

    def label(x, y, text, size=16, colour=paper, weight="normal", anchor="start"):
        items.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" '
                     f'font-weight="{weight}" text-anchor="{anchor}">{text}</text>')

    def line(x, y, x2, y2, colour=grid, width=1):
        items.append(f'<line x1="{x}" y1="{y}" x2="{x2}" y2="{y2}" '
                     f'stroke="{colour}" stroke-width="{width}"/>')

    label(32, 43, "Can the search separate two signals at a crossing?", 27, weight="bold")
    label(32, 75, "Arecibo backgrounds   /   32:1 injected energy ratio   /   16-bin bend at each end", 17, quiet)
    label(32, 119, "One injection on FG00091", 19, weight="bold")
    label(32, 146, "Frequency relative to the crossing (Hz)", 15, quiet)
    for hz in range(-4, 9, 2):
        y = 340-20*hz
        line(71, y, 520, y)
        label(56, y+5, hz, 14, quiet, anchor="end")
    for t in (-50, -25, 0, 25, 50):
        x = round(295.5+224.5*t/HALF)
        line(x, 160, x, 429)
        label(x, 449, t, 14, quiet, anchor="middle")
    label(295, 475, "Time from midpoint (s)", 15, quiet, anchor="middle")
    for k, (colour, desc) in enumerate(((orange, "Bright input"), (teal, "Weak input"), (blue, "Fitted path"))):
        x = 58+k*157
        line(x, 501, x+23, 501, colour, 4)
        label(x+30, 506, desc, 14)
        points = []
        for i in range(161):
            u = i/80-1
            t = HALF*u
            bright = float(r["bright_rate"])*t+WIDTH*float(r["bend"])*u*u
            weak = float(r["weak_rate"])*t
            offset = float(r["primary_bin"])-float(r["bright_bin"])
            curve = sum(float(r[name])*u**j for j, name in enumerate(("a", "b", "c")))
            fit = float(r["primary_rate"])*t+WIDTH*(offset+curve)
            points.append(f"{295.5+224.5*u:.2f},{340-20*(bright, weak, fit)[k]:.2f}")
        style = 'stroke-width="3" stroke-dasharray="6 6"' if k == 2 else 'stroke-width="5"'
        items.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{colour}" {style}/>')
    line(551, 106, 551, 495)
    label(584, 119, "All 60 placements on 15 recordings", 19, weight="bold")
    for j, (data, colour, caption) in enumerate(((tests, teal, "Weak targets recovered"),
                                                (controls, orange, "Extra reports with only the bright signal added"))):
        y = 164+j*177
        label(584, y, caption, 16, colour, "bold")
        for k, (m, title) in enumerate((("track", "Straight"), ("wide", "Wider straight"), ("fit", "Fitted curve"))):
            count = sum(r[m+"_reports"] == "2" if j else int(r[m+"_positive"]) for r in data)
            pos = y+34+36*k
            label(584, pos+5, title)
            line(722, pos, 1004, pos, grid, 14)
            if count:
                line(722, pos, 722+4.7*count, pos, colour, 14)
            label(1049, pos+5, count, 16, paper, "bold", "end")
    label(584, 500, "All methods allow up to two reports.", 15, quiet)
    return "\n".join(items+["</g></svg>", ""])


if __name__ == "__main__":
    print(render(read(RESULTS/"fit-scores.csv")), end="")
