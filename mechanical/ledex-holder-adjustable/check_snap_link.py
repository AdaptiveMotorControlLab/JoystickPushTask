"""Clearance checks for the snap link (make_snap_link.py) and the front-exit constrainer (make_front_exit.py).

    python check_snap_link.py        # numpy, scipy, matplotlib (no CAD kernel); a few minutes
    python check_snap_link.py lift   # only the lift-off check

1. Moving parts over the push (home stop to 15 mm, then to 36 mm): the plunger with its pressed pin, the snap link,
   the axle collar, the arm and the cube, against the constrainers (wide window, on the rig, and front exit), the
   joystick holder and component and the Ledex body; and the moving parts against each other.
2. Taking a front-exit constrainer off (front slit and front exit): joystick held forward at a push P, constrainer lifted straight up by 0-100 mm,
   smallest gap to every part, with the link left on.
Ledex at the recommended link layout (axis Z 60.7, 3 mm stroke at neutral), pivot mid-body, as make_ledex_holder.py.
Gaps come from surface points (~0.4 mm apart), so they read up to ~0.2 mm high; a part passing through a wall shows
as a gap near 0.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "simulations", "ledex_femm"))
import rig_geometry as rg  # noqa: E402
import plunger_link as pl  # noqa: E402

LX = rg.LEDEX
CON = os.path.join(HERE, "..", "joystick-1d-axis-constrainer")
CONSTRAINERS = {"wide window": rg.CON_WINDOW_FILE,
                "front slit": "joystick_1d_axis_constrainer_38x38x56_ledex_front_slit",
                "front exit": "joystick_1d_axis_constrainer_38x38x56_ledex_front_exit"}
LINK_FILE = "snap_link_pre0p10.stl"      # the three preload versions share the outline
PIN_FILE = "plunger_pin_press2p65.stl"
PIN_HEAD_Y = -(3.70 + 0.8)               # head's outer face on the plunger's -Y side
H = rg.SHAFT_BASE + rg.LINK_Z_REC
Z_A = rg.LINK_Z_REC
FACE_X = -rg.ATTACH_R - rg.LINK + rg.PIN_FROM_TIP - LX["protrude"] - 3.0


def stl(name, folder=HERE):
    return rg.read_stl(os.path.join(folder, name))


def points(T, step=0.4):
    pts = [T.reshape(-1, 3), T.mean(axis=1)]
    a, b, c = T[:, 0], T[:, 1], T[:, 2]
    size = np.max(np.linalg.norm(np.stack([b - a, c - a]), axis=2), axis=0)
    k = int(np.clip(np.ceil(size.max() / step), 1, 16))
    for i in range(k + 1):
        for j in range(k + 1 - i):
            sel = size > step
            pts.append(a[sel] + i / k * (b[sel] - a[sel]) + j / k * (c[sel] - a[sel]))
    return np.vstack(pts)


def constrainer(name):
    return rg._swap(stl(CONSTRAINERS[name] + ".stl", CON), dz=rg.CON_Z0)


def moving(push, d_p=rg.PIVOT_DEPTH):
    """World triangles of everything that moves with the push."""
    k = pl.kinematics(push, d_p, Z_A, 3.0)
    th = np.radians(k["tilt_deg"][0])
    sx, sz, px, stroke = k["collar_x"][0], k["collar_z"][0], k["pin_x"][0], k["stroke_mm"][0]
    out = {"plunger": stl("ledex_plunger.stl", os.path.join(HERE, "..", "ledex-195224-model"))
           + np.array([FACE_X + stroke, 0, H])}
    p = stl(PIN_FILE)
    out["pin"] = np.stack([p[..., 0] + px, p[..., 2] + PIN_HEAD_Y, p[..., 1] + H], axis=-1)
    t = stl(LINK_FILE)
    t = np.stack([t[..., 0], t[..., 2], -t[..., 1]], axis=-1)            # print frame -> use frame
    phi = np.arctan2(sz - Z_A, sx - px)
    x = t[..., 0] * np.cos(phi) - t[..., 2] * np.sin(phi)
    z = t[..., 0] * np.sin(phi) + t[..., 2] * np.cos(phi)
    out["link"] = np.stack([x + px, t[..., 1], z + H], axis=-1)
    col = stl("link_collar_axle.stl") + np.array([0, 0, rg.SHAFT_BASE + Z_A])
    out["collar"] = rg.tilt_world(col, d_p, th)
    out["arm"] = rg.tilt_world(rg.part_mesh("shaft"), d_p, th)
    out["cube"] = rg.tilt_world(rg.part_mesh("cube"), d_p, th)
    return out, k["tilt_deg"][0]


def gap(tree, pts):
    return tree.query(pts, distance_upper_bound=6.0)[0].min()


def motion_check():
    fixed = {n: constrainer(n) for n in CONSTRAINERS}
    fixed["holder"] = rg.part_mesh("holder")
    fixed["component"] = rg.part_mesh("component")
    fixed["ledex"] = stl("ledex_body.stl", os.path.join(HERE, "..", "ledex-195224-model")) + np.array([FACE_X, 0, H])
    trees = {n: cKDTree(points(t, 0.4)) for n, t in fixed.items()}
    pairs = [("link", "arm"), ("link", "collar"), ("link", "plunger"), ("link", "pin"), ("pin", "collar"),
             ("plunger", "collar"), ("plunger", "arm"), ("pin", "arm")]
    by_design = {("link", "collar"), ("link", "pin"), ("link", "plunger")}   # seated on the axles, in the slot
    for lo, hi in ((rg.stop_push(rg.PIVOT_DEPTH), 15.0), (15.0, 36.0)):
        worst = {}
        for push in np.linspace(lo, hi, 13):
            parts, _ = moving(push)
            pts = {n: points(t) for n, t in parts.items() if n not in ("cube",)}
            for a, b in pairs:
                d = gap(cKDTree(pts[b]), pts[a])
                if d < worst.get((a, b), (np.inf,))[0]:
                    worst[(a, b)] = d, push
            for a in ("link", "pin", "collar", "plunger"):
                for b, tr in trees.items():
                    if (a, b) == ("plunger", "ledex"):
                        continue
                    d = gap(tr, pts[a])
                    if d < worst.get((a, b), (np.inf,))[0]:
                        worst[(a, b)] = d, push
        print("push {:.2f} to {:.0f} mm, smallest gap (at push):".format(lo, hi))
        for (a, b), (d, at) in sorted(worst.items(), key=lambda kv: kv[1][0]):
            if np.isfinite(d):
                print("  {:8s} - {:12s} {:5.2f} mm at {:5.1f}{}".format(a, b, d, at,
                                                                      "  (seated / in the slot)" if (a, b) in by_design else ""))
        print("  (other pairs > 6 mm)")


def lift_check(name, pushes=(25.0, 30.0, 36.0, 42.0), lifts=np.arange(0.0, 100.1, 1.0)):
    con = cKDTree(points(constrainer(name), 0.5))
    ledex = stl("ledex_body.stl", os.path.join(HERE, "..", "ledex-195224-model")) + np.array([FACE_X, 0, H])
    print("taking off the {} constrainer: smallest gap over a 0-100 mm straight lift".format(name))
    for push in pushes:
        parts, tilt = moving(push)
        parts["ledex"] = ledex
        row = []
        for n, t in parts.items():
            pts = points(t, 0.5)
            pts = pts[(np.abs(pts[:, 0]) < 25) & (np.abs(pts[:, 1]) < 25) & (pts[:, 2] > rg.CON_Z0 - 1)]
            best = (np.inf, 0.0)
            for h in lifts:      # lifting the constrainer by h = moving the parts down by h
                d = gap(con, pts - np.array([0, 0, h])) if len(pts) else np.inf
                if d < best[0]:
                    best = (d, h)
            row.append("{} {:.2f}{}".format(n, best[0], " @{:.0f}".format(best[1]) if best[0] < 0.5 else ""))
        print("  push {:4.0f} mm (tilt {:4.1f} deg): ".format(push, tilt) + ", ".join(row), flush=True)


if __name__ == "__main__":
    if "lift" not in sys.argv[1:]:
        motion_check()
    lift_check("front slit", pushes=(20.0, 25.0, 30.0, 36.0))
    lift_check("front exit")
