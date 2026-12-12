"""Single-trial push trajectories per trial type of a perturbation-pilot session, one subplot per group on one row,
with the group average on top and the reward zone shaded.

    python scripts/plot_push_trials.py SESSION [--align cue|onset] [--param FILE] [--blocks 50 100 100 250]
                                       [--pre MS] [--post MS] [--out PREFIX]

--align cue   : aligned to the success cue (code 10); each perturbed trial gets a marker at its magnet onset (code 20)
                and a darker stretch over its pulse (code 20 -> 21).
--align onset : aligned to the push crossing the perturbation onset position (the VI's magnet trigger: first sample
                after paw release with push <= `start X2`); perturbed trials use their own row's position (2 or 3.3 mm),
                no-force trials 2 mm. The median pulse window is shaded and each trial gets a marker at its success cue.

Groups (rewarded trials, by parameter row): baseline first / middle / last 15; random block 1 / 4 / 7 V x 2 / 3.3 mm and
its catch (omission) trials; fixed block first 15 perturbed, the 15 perturbed trials just before its first omission,
the last 15 perturbed, and its omissions; washout first 5, middle 15 and last 15 of the washout trials so far.
Thin lines = single trials; thick line = mean (median for groups of <= 5). Reward zone = the file's end-box push bounds
converted with the group's median home voltage (homes vary ~±0.45 mm between trials). Uses the loader of
plot_push_shapes.py (home, mm scale, skipped unpaid successes). Needs numpy + matplotlib (plotting venv).
"""
import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

import plot_push_shapes as P  # noqa: E402

BASE_RAMP = ["#a9a9a9", "#6b6b6b", "#1a1a1a"]
OMIT_C = "#8a8d93"


def middle(seq, n):
    start = max((len(seq) - n) // 2, 0)
    return seq[start:start + n]


def groups(trs):
    blk = {name: sorted([t for t in trs if P.block_of(t["row"]) == name], key=lambda t: t["row"]) for name in P.BLOCKS}
    base, rnd, fix, wash = blk["Baseline"], blk["Random"], blk["Fixed"], blk["Washout"]
    out = [("Baseline\nfirst 15", base[:15], BASE_RAMP[0]),
           ("Baseline\nmiddle 15", middle(base, 15), BASE_RAMP[1]),
           ("Baseline\nlast 15", base[-15:], BASE_RAMP[2])]
    for v, c in P.force_colours(trs).items():
        for onset, nm in ((P.EARLY, "2 mm"), (P.LATE, "3.3 mm")):
            out.append((f"Random\n{v:g} V · {nm}", [t for t in rnd if t["mag"] == v and t["onset"] == onset], c))
    out.append(("Random\nomissions", [t for t in rnd if t["mag"] == 0], OMIT_C))
    pert = [t for t in fix if t["mag"] > 0]
    omit = [t for t in fix if t["mag"] == 0]
    first_omit = omit[0]["row"] if omit else P.BLOCKS["Fixed"][1] + 1
    fv = "/".join(f"{v:g}" for v in sorted({t["mag"] for t in pert})) or "?"
    out += [(f"Fixed {fv} V\nfirst 15", pert[:15], P.FIXED_RAMP[0]),
            (f"Fixed {fv} V\n15 before 1st omission", [t for t in pert if t["row"] < first_omit][-15:],
             P.FIXED_RAMP[1]),
            (f"Fixed {fv} V\nlast 15", pert[-15:], P.FIXED_RAMP[2]),
            ("Fixed\nomissions", omit, OMIT_C),
            ("Washout\nfirst 5", wash[:5], P.WASH_EARLY),
            ("Washout\nmiddle 15", middle(wash, 15), "#1f9c7a"),
            ("Washout\nlast 15", wash[-15:], P.WASH_LATE)]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("--align", choices=("cue", "onset"), default="cue")
    ap.add_argument("--param", default=P.DEFAULT_PARAM)
    ap.add_argument("--blocks", type=int, nargs=4, default=[50, 100, 100, 250])
    ap.add_argument("--pre", type=int, default=None, help="ms before alignment (default 900 cue / 300 onset)")
    ap.add_argument("--post", type=int, default=None, help="ms after alignment (default 600 cue / 1300 onset)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    onset_mode = a.align == "onset"
    pre = a.pre if a.pre is not None else (300 if onset_mode else 900)
    post = a.post if a.post is not None else (1300 if onset_mode else 600)
    first = 1
    for name, n in zip(("Baseline", "Random", "Fixed", "Washout"), a.blocks):
        P.BLOCKS[name] = (first, first + n - 1)
        first += n
    out = a.out or os.path.join(os.getcwd(), f"push_trials_{a.align}_{a.session}")

    rows = [ln.split("\t") for ln in open(a.param).read().splitlines() if ln.strip()]
    zone_v = sorted({(float(r[10]), float(r[12])) for r in rows})
    assert len(zone_v) == 1, f"end box changes between rows: {zone_v}"
    zlo_v, zhi_v = zone_v[0]

    trials, js, skipped = P.load_trials(a.session, a.param)
    lag, trs = P.traces(trials, js, pre, post)
    grp = groups(trs)

    def anchor(t):
        if not onset_mode:
            return t["cue"]
        thr = t["onset"] if (t["mag"] > 0 and t["onset"] in (P.EARLY, P.LATE)) else P.EARLY
        return P.crossing(t, js, thr)

    plt.rcParams.update({"font.family": "Arial"})
    fig, axes = plt.subplots(1, len(grp), figsize=(2.0 * len(grp), 4.6), sharex=True, sharey=True,
                             facecolor="white")
    every = []
    for ax, (title, g, colour) in zip(axes, grp):
        keep, tr_mm = [], []
        for t in g:
            x0 = anchor(t)
            if x0 is None:
                continue
            keep.append((t, x0))
            tr_mm.append((t["home"] - js[x0 + lag]) * P.MM_PER_V)
        tr_mm = np.array(tr_mm)
        if len(keep):
            every.append(tr_mm)
            home = np.median([t["home"] for t, _ in keep])
            ax.axhspan((home - zhi_v) * P.MM_PER_V, (home - zlo_v) * P.MM_PER_V, color="#e8c547", alpha=0.18,
                       lw=0, zorder=0)
            if onset_mode:
                on = [t["mag_on"] - x0 for t, x0 in keep if np.isfinite(t["mag_on"])]
                off = [t["mag_off"] - x0 for t, x0 in keep if np.isfinite(t["mag_off"])]
                if on:
                    ax.axvspan(np.median(on), np.median(off), color="#b8243f", alpha=0.10, lw=0, zorder=0)
            for (t, x0), y in zip(keep, tr_mm):
                ax.plot(lag, y, color=colour, lw=0.6, alpha=0.35, zorder=2)
                ev = (t["cue"] - x0) if onset_mode else (t["mag_on"] - x0)
                if np.isfinite(ev) and lag[0] <= ev <= lag[-1]:
                    i = int(ev) - lag[0]
                    ax.plot(ev, y[i], "o", ms=3.6, mfc=P.INK, mec="white", mew=0.6, zorder=7)
            avg = np.median(tr_mm, 0) if len(tr_mm) <= P.SMALL_N else tr_mm.mean(0)
            ax.plot(lag, avg, color="white", lw=3.4, zorder=5)
            ax.plot(lag, avg, color=colour if colour not in BASE_RAMP[:1] else "#555555", lw=2.0, zorder=6)
        stat = "median" if len(keep) <= P.SMALL_N else "mean"
        ax.set_title(f"{title}\nn={len(keep)} · {stat}", fontsize=8.5, color=P.INK, loc="left")
        ax.axvline(0, color=P.INK2, lw=0.7, ls=":")
        ax.axhline(0, color=P.GRID, lw=0.7, zorder=1)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        for s in ("left", "bottom"):
            ax.spines[s].set_color(P.INK2)
        ax.tick_params(colors=P.INK2, labelsize=7)

    allv = np.concatenate(every)
    lo, hi = np.percentile(allv, [0.2, 99.8])
    axes[0].set_ylim(min(lo, -0.5) - 0.3, max(hi, 8.0) + 0.3)
    axes[0].set_xlim(lag[0], lag[-1])
    axes[0].set_ylabel("Push from home (mm, approx.)", fontsize=9, color=P.INK2)
    xl = "ms from onset crossing" if onset_mode else "ms from success cue"
    for ax in axes:
        ax.set_xlabel(xl, fontsize=7.5, color=P.INK2)

    if onset_mode:
        head = "aligned to perturbation onset position (perturbed: own row's 2 / 3.3 mm; no force: 2 mm)"
        note = ("Dots = each trial's success cue. Red band = median magnet pulse (code 20 → 21) of the perturbed trials "
                "in that panel.")
    else:
        head = "aligned to success cue"
        pulse = [t["mag_off"] - t["mag_on"] for t in trs if t["mag"] > 0 and np.isfinite(t["mag_off"])]
        note = (f"Dots = each trial's magnet onset (code 20; median pulse {np.median(pulse):.0f} ms)." if pulse
                else "Dots = each trial's magnet onset (code 20).")
    fig.suptitle(f"{a.session} · single rewarded pushes per trial type, {head}", x=0.005, ha="left",
                 fontsize=12, color=P.INK, fontweight="bold")
    fig.text(0.005, 0.01, f"Thin lines = single trials; thick = mean (median if n ≤ {P.SMALL_N}). Yellow band = reward "
             f"zone ({zhi_v:g}–{zlo_v:g} V push, hold 50 ms) at the panel's median home. {note} Home = mean push "
             "50 ms before the go cue; 33.9 mm/V (3 Nov calibration, earlier mount). Timeouts not shown; "
             f"{skipped} rewarded trial(s) without a success cue skipped. Washout groups cover the washout so far.",
             fontsize=8, color=P.INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.94), w_pad=0.6)
    fig.savefig(out + ".png", dpi=170, facecolor="white")
    print(f"wrote {out}.png")
    for title, g, _ in grp:
        rws = [t["row"] for t in g]
        print(f"  {title.replace(chr(10), ' '):34s} n={len(g):3d} rows {min(rws) if rws else '-'}-{max(rws) if rws else '-'}")


if __name__ == "__main__":
    main()
