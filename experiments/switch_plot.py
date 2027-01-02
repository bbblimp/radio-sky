"""Draw F74 joint matches and the short-burst diagnostic from the recorded counts."""

from html import escape

from experiments.refinement_scores import RESULTS, read
from experiments.switch_inputs import ARMS


def render(rows):
    def select(arm="all", span="all", policy="five", slots=3):
        r, = [r for r in rows if r["source"] == "all" and r["arm"] == arm and r["span"] == span
              and r["policy"] == policy and int(r["slots"]) == slots]
        n = (7 if arm == "all" else 1)*32
        if int(r["n"]) != n*(2 if span == "all" else 1) or int(r["controls"]) != n:
            raise ValueError("Wrong trial or control count")
        return r

    def counts(arm, span="all"):
        return [int(select(arm, span, m, k)["joint"])
                for m, k in (("original", 2), ("five", 2), ("five", 3))]

    bg, muted, white = "#102438", "#b6ccda", "#f8fbff"
    blue, green, gold = "#76b9ff", "#54dec1", "#ffb36d"
    a = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 544" role="img" aria-labelledby="title desc">',
         '<title id="title">Locating synthetic bursts on four PG recordings</title>',
         '<desc id="desc">Matches require correct timing, frequency and drift. The mask change helps during gaps. A third search helps with two bright lines. Short bursts are hardest.</desc>',
         '<g font-family="DejaVu Sans, sans-serif">']

    def rect(x, y, w, h, fill):
        if w > 0:
            a.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"/>')

    def label(x, y, s, size=16, colour=white, weight=400, align="start"):
        a.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{colour}" font-weight="{weight}" '
                 f'text-anchor="{align}">{escape(str(s))}</text>')

    rect(0, 0, 1120, 544, bg)
    label(36, 40, "RADIO SKY    /    F74     •     FOUR ARECIBO BACKGROUNDS", 15, green, 700)
    label(36, 84, "Which bursts did we locate?", 33, white, 700)
    label(36, 116, "Each match needs the right time, frequency and drift. All 448 bursts were injected.", 19, muted)
    for x, text, colour in ((36, "Original", blue), (158, "Added by mask choice", green),
                            (414, "Added by third search", gold)):
        rect(x, 151, 15, 15, colour)
        label(x+24, 165, text, 16, colour, 700)
    rect(702, 145, 1, 333, "#435d72")
    names = ("Steady", "Gap", "Jump", "Two hops", "Changing slope", "Parallel lines", "Crossing lines")
    table = [counts(arm) for arm in ARMS]
    if list(map(sum, zip(*table))) != counts("all") or int(select()["loss"]) or int(select(slots=2)["loss"]):
        raise ValueError("Stacked gains require nested recoveries")
    for j, (name, values) in enumerate(zip(names, table)):
        y = 201+41*j
        label(36, y+16, name, 17)
        rect(202, y, 384, 20, "#25425a")
        prev = 0
        for n, colour in zip(values, (blue, green, gold)):
            if not prev <= n <= 64:
                raise ValueError("Inconsistent gains")
            rect(202+6*prev, y, 6*(n-prev), 20, colour)
            prev = n
        label(607, y+16, f"{prev} / 64", 16, white, 700)
    label(735, 165, "Matches by burst duration", 20, white, 700)
    for j, (span, name) in enumerate((("1", "6.7 seconds"), ("3", "20.1 seconds"))):
        y = 202+85*j
        r = select(span=span)
        n = int(r["joint"])
        label(735, y, name, 17)
        label(1080, y, f"{n} / 224", 17, green, 700, "end")
        rect(735, y+14, 345, 20, "#25425a")
        rect(735, y+14, round(345*n/224, 2), 20, green)
    before, middle, after = counts("all")
    label(735, 386, f"{before}  →  {middle}  →  {after}", 30, white, 700)
    label(735, 416, "Total matches at each step", 17, muted)
    label(735, 452, 'Extra reports on 224 controls', 16, muted)
    label(735, 476, f'{select(policy="original", slots=2)["secondary_ctrl"]} original     •     '
          f'{int(select()["secondary_ctrl"])+int(select()["third_ctrl"])} combined', 17, white, 700)
    label(36, 514, "Different trials share recordings and controls. These counts describe this experiment only.", 16, muted)
    return "\n".join(a+["</g></svg>", ""])


if __name__ == "__main__":
    print(render(read(RESULTS/"blind-summary.csv")), end="")
