"""Average push trajectory per trial type and block for a perturbation-pilot session, rewarded trials aligned to the
success cue (EVENTS code 10).

    python scripts/plot_push_shapes.py SESSION [--param FILE] [--blocks 50 100 100 250] [--out PREFIX]
                                       [--pre 600] [--post 900]

SESSION is the base name in RIG1_DATA (e.g. blackmamba_20261204_1). Safe to run while the session is still writing
(partial trailing records are dropped; the trial in progress is ignored).

Push = `ai1`, joystick-file column 0 (forward push lowers the voltage). Displacement in mm = (home - V) x 33.9, with
home = the mean push voltage over the 50 ms before that trial's go cue (code 7; paw on pad, object held at home). The
33.9 mm/V scale is the 3 Nov calibration on the earlier mount (`calibration/joystick-volts-mm.md`): treat mm as
approximate. Trial type comes from the parameter-file row in code 3 (`mag` column 16, onset `start X2` column 8).
Rewarded trials without a cue (unpaid successes) cannot be cue-aligned and are skipped. Fixed and washout blocks are
split into thirds by row; washout is the first 5 and the last 20 rewarded washout trials. --blocks gives the row
counts of Baseline, Random, Fixed and Washout (default: the 4 Dec pilot file; the 3 Dec file was 30 100 100 270 and
needs --param of its old version).
Baseline = the last 15 rewarded baseline trials by default (--baseline-last 0 for all), in every panel.
Writes PREFIX.png (200 dpi). Needs numpy + matplotlib (plotting venv, not the rig's Python 3.6).
"""
import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = r"C:\Users\Mathis_Lab_1\Desktop\RIG1_DATA"
DEFAULT_PARAM = os.path.join(
    ROOT, "parameters", "training", "07_perturbation_pilot_50baseline_100random_100fixed_250washout_move1p5s.txt")
MM_PER_V = 33.9
EARLY, LATE = 2.425, 2.387                  # start X2 onset thresholds (~2 mm, ~3.3 mm)
BLOCKS = {}                                  # name -> (first row, last row), set in main from --blocks

INK, INK2, GRID = "#1a1a1a", "#5f5f5f", "#e6e6e6"
FORCE_RAMP = ["#d9731c", "#3b62e0", "#b8243f"]      # random-block voltages, lowest -> highest (e.g. 1 / 4 / 7 V)
CATCH_C, BASE_C = "#8a8d93", "#1a1a1a"
FIXED_RAMP = ["#9cc0f5", "#4f7fe8", "#1c3a9e"]       # early / mid / late, light -> dark
WASH_EARLY, WASH_LATE = "#8fd3bd", "#0a5442"


def read(path, ncol):
    a = np.fromfile(path, ">f8")
    return a[:len(a) // ncol * ncol].reshape(-1, ncol)


def load_trials(session, param):
    rows = [ln.split("\t") for ln in open(param).read().splitlines() if ln.strip()]
    par = np.array([[float(r[7]), float(r[15])] for r in rows])          # onset V, mag V
    ev = read(os.path.join(DATA, "EVENTS_" + session), 4)
    ev = ev[ev[:, 0] != 90]
    js = read(os.path.join(DATA, "joystick_" + session), 5)[:, 0]
    starts = np.where(ev[:, 0] == 3)[0]
    trials, skipped = [], 0
    for k, i in enumerate(starts):
        end = starts[k + 1] if k + 1 < len(starts) else len(ev)
        seg, before = ev[i:end], ev[:i]
        if not (seg[:, 0] == 4).any():
            continue                                                      # timeout or in progress
        cue = seg[seg[:, 0] == 10]
        if not len(cue):
            skipped += 1
            continue
        row = int(ev[i, 3])
        go = int(before[before[:, 0] == 7][-1, 1])
        t = {"row": row, "onset": par[row - 1, 0], "mag": par[row - 1, 1], "cue": int(cue[0, 1]),
             "home": js[max(go - 50, 0):go].mean(), "c3": int(ev[i, 1]),
             "release": int(before[np.isin(before[:, 0], (6, 8, 9))][-1, 1])}
        on = seg[(seg[:, 0] == 20) & (seg[:, 3] > 0)]
        t["mag_on"] = on[0, 1] if len(on) else np.nan
        off = seg[(seg[:, 0] == 21) & (seg[:, 1] >= t["mag_on"])] if len(on) else seg[:0]
        t["mag_off"] = off[0, 1] if len(off) else np.nan
        trials.append(t)
    return trials, js, skipped


def block_of(row):
    return next(name for name, (a, b) in BLOCKS.items() if a <= row <= b)


def force_colours(trs):
    """Random-block magnet voltages (from the data) -> colour, lowest to highest along FORCE_RAMP."""
    levels = sorted({t["mag"] for t in trs if block_of(t["row"]) == "Random" and t["mag"] > 0})
    assert len(levels) <= len(FORCE_RAMP), f"more random-block voltages than colours: {levels}"
    return {v: FORCE_RAMP[i] for i, v in enumerate(levels)}


def crossing(t, js, thr):
    """First sample from paw release on with push <= thr (the VI's Case 1 rule for firing the magnet)."""
    seg = js[t["release"]:t["cue"] + 1]
    hit = np.nonzero(seg <= thr)[0]
    return t["release"] + int(hit[0]) if len(hit) else None


def anchor_of(t, js, anchor):
    if anchor == "cue":
        return t["cue"]
    if anchor not in t["x"]:
        t["x"][anchor] = crossing(t, js, anchor)
    return t["x"][anchor]


def traces(trials, js, pre, post):
    lag = np.arange(-pre, post + 1)
    out = []
    for t in trials:
        t["x"] = {}
        lo, hi = t["release"] - pre - 2000, t["cue"] + post + 2000   # covers every anchor we use
        if lo < 0 or hi >= len(js):
            continue
        out.append(t)
    return lag, out


def aligned(group, js, lag, anchor):
    """Traces of the trials in group aligned on anchor ('cue' or an onset voltage); drops non-crossing trials."""
    keep, rows = [], []
    for t in group:
        a = anchor_of(t, js, anchor)
        if a is None:
            continue
        keep.append(t)
        if VELOCITY:   # smooth position (VEL_SMOOTH ms boxcar), then differentiate: mm/s, forward push positive
            pad = VEL_SMOOTH
            y = (t["home"] - js[a + np.arange(lag[0] - pad, lag[-1] + pad + 1)]) * MM_PER_V
            y = np.convolve(y, np.ones(VEL_SMOOTH) / VEL_SMOOTH, mode="same")
            rows.append(np.gradient(y)[pad:-pad] * 1000.0)
        else:
            rows.append((t["home"] - js[a + lag]) * MM_PER_V)
    return keep, np.array(rows)


def thirds(trs, lo, hi):
    edges = np.linspace(lo, hi + 1, 4).round().astype(int)
    return [([t for t in trs if a <= t["row"] < b], a, b - 1) for a, b in zip(edges[:-1], edges[1:])]


JS, ANCHOR, DROPPED = None, "cue", {}
VELOCITY, VEL_SMOOTH = False, 11     # --signal velocity; boxcar width (ms) before differentiating
SMALL_N = 5                          # groups this small are drawn as median ± IQR instead of mean ± SEM


def draw(ax, lag, group, colour, label, ls="-", lw=1.8, anchor=None):
    anchor = ANCHOR if anchor is None else anchor
    group, m = aligned(group, JS, lag, anchor)
    if not group:
        return
    if len(m) <= SMALL_N:            # few trials: median with interquartile band
        mean = np.median(m, 0)
        lo, hi = np.percentile(m, [25, 75], axis=0)
        tag = f"n={len(m)}, median"
    else:                            # mean with SEM band
        mean = m.mean(0)
        sem = m.std(0, ddof=1) / np.sqrt(len(m))
        lo, hi, tag = mean - sem, mean + sem, f"n={len(m)}"
    ax.fill_between(lag, lo, hi, color=colour, alpha=0.18, lw=0)
    ax.plot(lag, mean, color=colour, ls=ls, lw=lw, label=f"{label} ({tag})", solid_capstyle="round")


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=10, color=INK, fontweight="bold")
    ax.axvline(0, color=INK2, lw=0.8, ls=":")
    ax.axhline(0, color=GRID, lw=0.8, zorder=0)
    ax.grid(axis="y", color=GRID, lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(INK2)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.legend(frameon=False, fontsize=7.5, loc="upper left", labelcolor=INK)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--param", default=DEFAULT_PARAM)
    ap.add_argument("--blocks", type=int, nargs=4, default=[50, 100, 100, 250],
                    help="rows in Baseline, Random, Fixed, Washout (the rest of the file is ignored)")
    ap.add_argument("--out", default=None)
    ap.add_argument("--align", choices=("cue", "onset"), default="cue",
                    help="cue: success cue (code 10); onset: crossing of the perturbation onset position")
    ap.add_argument("--signal", choices=("position", "velocity"), default="position",
                    help="velocity: d(push)/dt in mm/s from position smoothed with an 11 ms boxcar")
    ap.add_argument("--baseline-last", type=int, default=15,
                    help="use only the last N rewarded baseline trials, everywhere baseline is drawn (0 = all)")
    ap.add_argument("--pre", type=int, default=600, help="ms before the alignment point")
    ap.add_argument("--post", type=int, default=900, help="ms after the alignment point")
    a = ap.parse_args()
    first = 1
    for name, n in zip(("Baseline", "Random", "Fixed", "Washout"), a.blocks):
        BLOCKS[name] = (first, first + n - 1)
        first += n
    out = a.out or os.path.join(os.getcwd(), f"push_shapes_{a.align}_{a.session}")

    global JS, ANCHOR, VELOCITY
    trials, js, skipped = load_trials(a.session, a.param)
    JS = js
    VELOCITY = a.signal == "velocity"
    onset_mode = a.align == "onset"
    ANCHOR = EARLY if onset_mode else "cue"
    lag, trs = traces(trials, js, a.pre, a.post)
    if onset_mode:   # check the crossing rule against the VI's own code 3 on trials whose row fires at a threshold
        d = [crossing(t, js, t["onset"]) - t["c3"] for t in trs
             if t["onset"] in (EARLY, LATE) and crossing(t, js, t["onset"]) is not None]
        print(f"crossing - code 3 (ms), n={len(d)}: median {np.median(d):.0f}, 5-95% "
              f"{np.percentile(d, 5):.0f} to {np.percentile(d, 95):.0f}")
    by = {name: [t for t in trs if block_of(t["row"]) == name] for name in BLOCKS}
    last_row = max(t["row"] for t in trs)

    plt.rcParams.update({"font.family": "Arial"})
    fig, axes = plt.subplots(2, 3, figsize=(15, 8.4), sharex=True, sharey=True, facecolor="white")
    (a_base, a_re, a_rl), (a_fix, a_wash, a_cmp) = axes

    base = sorted(by["Baseline"], key=lambda t: t["row"])
    if a.baseline_last:
        base = base[-a.baseline_last:]
    draw(a_base, lag, base, BASE_C, "No force")
    base_title = (f"Baseline · last {len(base)} · rows {base[0]['row']}–{base[-1]['row']}" if a.baseline_last
                  else "Baseline · rows %d–%d" % BLOCKS["Baseline"])
    style(a_base, base_title)

    rnd = by["Random"]
    for ax, onset, name in ((a_re, EARLY, "2 mm"), (a_rl, LATE, "3.3 mm")):
        anc = onset if onset_mode else None
        draw(ax, lag, [t for t in rnd if t["mag"] == 0], CATCH_C, "Catch", ls="--", anchor=anc)
        for v, c in force_colours(trs).items():
            draw(ax, lag, [t for t in rnd if t["mag"] == v and t["onset"] == onset], c, f"{v:g} V", anchor=anc)
        style(ax, f"Random · onset {name} · rows %d–%d" % BLOCKS["Random"])

    fix = by["Fixed"]
    draw(a_fix, lag, base, BASE_C, "Baseline", ls="--", lw=1.2)
    draw(a_fix, lag, [t for t in fix if t["mag"] == 0], CATCH_C, "Catch", ls="--")
    pert = [t for t in fix if t["mag"] > 0]
    for (g, lo, hi), c, nm in zip(thirds(pert, *BLOCKS["Fixed"]), FIXED_RAMP, ("Early", "Mid", "Late")):
        draw(a_fix, lag, g, c, f"{nm} {lo}–{hi}")
    fixed_v = "/".join(f"{v:g}" for v in sorted({t["mag"] for t in pert})) or "?"
    style(a_fix, f"Fixed · {fixed_v} V at 2 mm · rows %d–%d" % BLOCKS["Fixed"])

    wash = sorted(by["Washout"], key=lambda t: t["row"])
    w_early, w_late = wash[:5], wash[-20:]
    rng = lambda g: f"{g[0]['row']}–{g[-1]['row']}" if g else "none yet"
    draw(a_wash, lag, base, BASE_C, "Baseline", ls="--", lw=1.2)
    draw(a_wash, lag, w_early, WASH_EARLY, f"First 5 · rows {rng(w_early)}")
    draw(a_wash, lag, w_late, WASH_LATE, f"Last 20 · rows {rng(w_late)}")
    style(a_wash, f"Washout so far · rows {BLOCKS['Washout'][0]}–{wash[-1]['row'] if wash else '-'}")

    f3 = thirds(pert, *BLOCKS["Fixed"])
    draw(a_cmp, lag, base, BASE_C, "Baseline", ls="--")
    draw(a_cmp, lag, f3[2][0], FIXED_RAMP[2], "Fixed late")
    draw(a_cmp, lag, w_early, WASH_EARLY, "Washout first 5")
    draw(a_cmp, lag, w_late, WASH_LATE, "Washout last 20")
    style(a_cmp, "Baseline vs late fixed vs washout")

    xlabel = "Time from onset-position crossing (ms)" if onset_mode else "Time from success cue (ms)"
    for ax in axes[1]:
        ax.set_xlabel(xlabel, fontsize=9, color=INK2)
    for ax in axes[:, 0]:
        ax.set_ylabel("Push velocity (mm/s, approx.; + = forward)" if VELOCITY else "Push from home (mm, approx.)",
                      fontsize=9, color=INK2)
    ax.set_xlim(lag[0], lag[-1])
    if not VELOCITY:
        top = max(max(ln.get_ydata().max() for a_ in axes.flat for ln in a_.get_lines() if len(ln.get_ydata()) > 2)
                  + 0.8, 8.2)   # room for the legend; never below the 4 Dec figures' 8.2 mm
        ax.set_ylim(-2.6, top)

    if onset_mode:
        what = "aligned to perturbation onset position (2 mm unless the panel says 3.3 mm)"
        note = ("Alignment = first sample after paw release with push ≤ 2.425 V (2 mm) or 2.387 V (3.3 mm), the VI's "
                "magnet trigger rule; no-force trials use the position the perturbed trials in the same panel use.")
    else:
        what = "aligned to success cue"
        note = "Dotted line = cue."
    if VELOCITY:
        note += (f" Velocity = derivative of each trial's push position after an {VEL_SMOOTH} ms moving average, "
                 "then averaged across trials.")
    sig = "push velocity" if VELOCITY else "pushes"
    fig.suptitle(f"{a.session} · rewarded {sig} {what} · mean ± SEM (n ≤ {SMALL_N}: median ± IQR) · up to row {last_row}",
                 x=0.01, ha="left", fontsize=12, color=INK, fontweight="bold")
    fig.text(0.01, 0.01, "Home = mean push 50 ms before the go cue; 33.9 mm/V (3 Nov calibration, earlier mount). "
             f"{note} Timeouts not shown; {skipped} rewarded trial(s) without a success cue skipped.",
             fontsize=8, color=INK2, wrap=True)
    fig.tight_layout(rect=(0, 0.03, 0.97, 0.96))
    fig.savefig(out + ".png", dpi=200, facecolor="white")
    print(f"wrote {out}.png  ({len(trs)} rewarded trials; " +
          ", ".join(f"{k} {len(v)}" for k, v in by.items()) + ")")


if __name__ == "__main__":
    main()
