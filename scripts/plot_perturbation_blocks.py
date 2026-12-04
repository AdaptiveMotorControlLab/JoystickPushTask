"""Draw the trial-by-trial block structure of a perturbation parameter file as a tile grid (one tile = one row = one trial).

Reads `start X2` (column 8, onset threshold), `mag` (column 16, magnet command V) and `magtime` (column 17) from the
file, so the figure always matches it. Blocks are given on the command line as name:rows.

    python scripts/plot_perturbation_blocks.py                      # the current pilot file, default blocks
    python scripts/plot_perturbation_blocks.py FILE --blocks Baseline:50 Random:100 Fixed:100 Washout:250 \
        --per-row 50 --theme dark --out PREFIX

Tile colour = condition: hue = force (1 / 4 / 7 V), light shade = early onset (2 mm push), dark shade = late onset
(3.3 mm push). Grey = no force; an outlined grey tile is a catch trial (no force inside a perturbation block).
Writes PREFIX.png (300 dpi) and PREFIX.svg. Needs matplotlib (Mac or a throwaway venv; not the rig's Python 3.6).
"""
import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DEFAULT_FILE = os.path.join(
    ROOT, "parameters", "training", "07_perturbation_pilot_50baseline_100random_100fixed_250washout_move1p5s.txt")
DEFAULT_OUT = os.path.join(ROOT, "docs", "images", "perturbation_pilot_blocks")

EARLY, LATE = 2.425, 2.387          # start X2 (V): ~2 mm and ~3.3 mm of push
FORCE_NAME = {1.0: "Low", 4.0: "Medium", 7.0: "High"}
# (mag V, onset) -> colour; validated all-pairs on the dark surface (dataviz validator, 4 Dec 2026).
COLOURS = {
    (1.0, EARLY): "#f2d264", (1.0, LATE): "#d9731c",
    (4.0, EARLY): "#6fa3f5", (4.0, LATE): "#3b62e0",
    (7.0, EARLY): "#f59cb4", (7.0, LATE): "#b8243f",
}
NOFORCE = "#6b6f76"
THEMES = {
    "dark": dict(bg="#1f1f1f", panel="#0f0f0f", ink="#f0efec", ink2="#b9b8b2", ring="#f0efec"),
    "light": dict(bg="#ffffff", panel="#f1f0ed", ink="#0b0b0b", ink2="#52514e", ring="#0b0b0b"),
}


def load(path):
    rows = [line.split("\t") for line in open(path).read().splitlines() if line.strip()]
    return [(float(r[7]), float(r[15]), float(r[16])) for r in rows]


def tile(ax, x, y, colour, ring=None):
    s, r = 0.78, 0.14
    ax.add_patch(FancyBboxPatch((x - s / 2, y - s / 2), s, s, boxstyle=f"round,pad=0,rounding_size={r}",
                                facecolor=colour, edgecolor=ring or "none", linewidth=1.6 if ring else 0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", default=DEFAULT_FILE)
    ap.add_argument("--blocks", nargs="+", default=["Baseline:50", "Random:100", "Fixed:100", "Washout:250"])
    ap.add_argument("--per-row", type=int, default=50)
    ap.add_argument("--theme", choices=sorted(THEMES), default="dark")
    ap.add_argument("--out", default=DEFAULT_OUT)
    a = ap.parse_args()
    th = THEMES[a.theme]

    trials = load(a.file)
    blocks = [(b.split(":")[0], int(b.split(":")[1])) for b in a.blocks]
    assert sum(n for _, n in blocks) == len(trials), "block sizes must add up to the row count"
    for o, m, _ in trials:
        assert m == 0 or (m, o) in COLOURS, f"no colour for {m} V at onset {o} V"
    pulse_ms = sorted({int(t) for _, m, t in trials if m > 0})

    n = a.per_row
    head, pad, gap = 1.5, 0.45, 0.7      # header height, panel padding, space between blocks (tile units)
    rows_per_block = [-(-k // n) for _, k in blocks]
    legend_h = 3.2
    height = sum(head + r + 2 * pad - 0.22 + gap for r in rows_per_block) + legend_h
    width = n + 2 * pad - 0.22

    plt.rcParams.update({"font.family": "Arial", "svg.fonttype": "none"})
    scale = 0.27                          # inches per tile
    m = 1.0                               # outer margin (tile units)
    fig = plt.figure(figsize=((width + 2 * m) * scale, (height + 2 * m) * scale), facecolor=th["bg"])
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-m, width + m)
    ax.set_ylim(height + m, -m)
    ax.axis("off")
    fs = 72 * scale                       # one tile ~ this many points

    y, first = 0.0, 0
    for (name, k), r in zip(blocks, rows_per_block):
        seg = trials[first:first + k]
        perturbed_block = any(m > 0 for _, m, _ in seg)
        ax.text(0, y + head * 0.55, name, color=th["ink"], fontsize=fs * 0.95, fontweight="bold", va="center")
        ax.text(width, y + head * 0.55, f"{first + 1}–{first + k}", color=th["ink2"], fontsize=fs * 0.8,
                va="center", ha="right")
        y += head
        ph = r + 2 * pad - 0.22
        ax.add_patch(FancyBboxPatch((0, y), width, ph, boxstyle="round,pad=0,rounding_size=0.35",
                                    facecolor=th["panel"], edgecolor="none"))
        for i, (o, m, _) in enumerate(seg):
            cx = pad - 0.11 + i % n + 0.5
            cy = y + pad - 0.11 + i // n + 0.5
            if m > 0:
                tile(ax, cx, cy, COLOURS[(m, o)])
            else:
                tile(ax, cx, cy, NOFORCE, ring=th["ring"] if perturbed_block else None)
        y += ph + gap
        first += k

    # Legend: no force + catch, then the six conditions (force × onset), as in the tile key.
    entries = [(NOFORCE, None, "No force"), (NOFORCE, th["ring"], "Catch (no force)")]
    for v in (1.0, 4.0, 7.0):
        entries.append((COLOURS[(v, EARLY)], None, f"{FORCE_NAME[v]} ({v:g} V) – early (2 mm)"))
        entries.append((COLOURS[(v, LATE)], None, f"{FORCE_NAME[v]} ({v:g} V) – late (3.3 mm)"))
    cols, colw = 4, width / 4
    for j, (c, ring, label) in enumerate(entries):
        lx, ly = (j // 2) * colw + 0.4, y + 0.3 + (j % 2) * 1.25
        tile(ax, lx, ly, c, ring)
        ax.text(lx + 0.75, ly, label, color=th["ink"], fontsize=fs * 0.75, va="center")
    pulse = " / ".join(f"{p} ms" for p in pulse_ms)
    ax.text(width, y + 2.65, f"One {pulse} magnet pulse per perturbed trial, starting when the push crosses the onset "
            "distance. Trials count rewards: a timed-out trial repeats with the same condition.",
            color=th["ink2"], fontsize=fs * 0.6, va="center", ha="right")

    for ext in ("png", "svg"):
        fig.savefig(f"{a.out}.{ext}", dpi=300, facecolor=th["bg"])
    print(f"wrote {a.out}.png and .svg")


if __name__ == "__main__":
    main()
