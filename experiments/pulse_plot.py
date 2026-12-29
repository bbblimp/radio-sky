"""Render the F48 comparison using one shared alert budget on pulse-only controls."""

from experiments.refinement_scores import RESULTS, read


def render(rows):
    data = [r for r in rows if r["split"] == "test" and r["mode"] == "equal"]
    paper, quiet, grid = "#f4faff", "#bed2e2", "#345268"
    colours = ("#60d8bd", "#ffba72", "#93b5e3")
    out = ['<svg xmlns="http://www.w3.org/2000/svg" role="img" viewBox="0 0 1100 563">',
           '<title>Finding a carrier with an external pulse clock</title>',
           '<desc>Many alerts land at offsets related to the pulse period. The mistimed clock '
           'finds no correct carriers in either pulsed case.</desc>',
           '<rect width="1100" height="563" rx="14" fill="#102438"/>',
           '<g font-family="DejaVu Sans, sans-serif">']

    def text(x, y, value, size=16, colour=paper, bold=False, anchor="start"):
        weight = "bold" if bold else "normal"
        out.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" '
                   f'fill="{colour}" text-anchor="{anchor}">{value}</text>')

    def bar(x, y, w, h, colour):
        out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{colour}"/>')

    def counts(case, method):
        sub = [r for r in data if r["case"] == case and r["method"] == method]
        if len(sub) != 10 or sum(int(r["n"]) for r in sub) != 1280:
            raise ValueError("Incomplete clock comparison")
        total, correct, offset = [sum(int(r[k] or 0) for r in sub) for k in ("alerts", "positive", "harmonic")]
        return correct, offset, total-correct-offset

    text(33, 43, "When a pulse clock helps, where does the alert land?", 26, bold=True)
    text(33, 75, "1,280 injections per condition on ten Arecibo backgrounds   /   20 alerts per 1,280 control blocks", 16, quiet)
    for x, label, colour in zip((34, 252, 591), ("Correct carrier", "Offset by 1–4 clock harmonics", "Other alert"), colours):
        bar(x, 98, 14, 14, colour)
        text(x+22, 111, label)
    for x, label, colour in zip((855, 940, 1033), ("Correct", "Offset", "Other"), colours):
        text(x, 149, label, 15, colour, True, "middle")
    for j, (case, label) in enumerate((("aligned", "Carrier during the simulated noise pulse"),
                                      ("opposite", "Carrier half a rotation later"))):
        y = 149+178*j
        text(33, y, label, 18, bold=True)
        for k, (method, name) in enumerate((("whole4", "Whole block"), ("wrong4", "Mistimed clock"),
                                            ("clock", "Clock, original grid"), ("clock4", "Clock, finer grid"))):
            if sum(counts("pulse", method)) != 20:
                raise ValueError("Unequal control load")
            v = counts(case, method)
            level = y+32+34*k
            text(45, level, name)
            x = 235
            bar(x, level-14, 540, 16, grid)
            for i, count in enumerate(v):
                length = count*.625
                bar(x, level-14, length, 16, colours[i])
                x += length
                text((855,940,1033)[i], level, count, 16, colours[i], True, "middle")
            if x > 775:
                raise ValueError("Extend plot axis")
    for tick in (0, 200, 400, 600, 800):
        text(235+.625*tick, 486, tick, 14, quiet, anchor="middle")
    text(34, 516, "Bars show alert counts. Only the green portion passes the carrier frequency test.", 15, quiet)
    text(34, 540, "The finer grid samples quarter bins. Whole-block and mistimed searches also use the finer grid.", 15, quiet)
    return "\n".join(out+["</g></svg>", ""])


if __name__ == "__main__":
    print(render(read(RESULTS/"pulse-grid.csv")), end="")
