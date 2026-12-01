"""Measured rig geometry: one source of truth for the joystick, holder, constrainer, washers and Ledex.

    python rig_geometry.py      # prints the stack-up, writes results/rig/stackup.csv

World frame (all models and the rig explorer): X along the push (+X away from the mouse), Y lateral, Z up from
the breadboard top, origin under the joystick axis. The lever models (lever.py, plunger_link.py, rig_forces.py)
use x = X and z = height above the shaft base (Z - SHAFT_BASE), with the pivot at z = -d_p.

Measured from the CAD in mechanical (joystick-holder, TS-1D1S00A-1294_stripped, joystick,
joystick-1d-axis-constrainer, joystick-handle-cube):
- Holder: base 86 x 31.8 x 5 mm (long side along Y), corner posts, top frame z 20.41-25.41 with a 25.3 mm hole.
- Component: body 25.3 mm dia x 11.53 mm drops through the hole, flange (29.75 mm) rests on the frame -> body
  bottom at Z 13.88; stub top at component z 29.3.
- Shaft (26 Nov 2026): 80 mm metal joystick (1.6 g, non-magnetic; mechanical/joystick/make_joystick_metal.py): base
  6.35 mm x 8 mm, 2.5 mm transition, 2.74 mm arm, rounded tip. Screwed onto the stub it stands 1 mm higher than the
  printed 89 mm PLA shaft did (cone on the stub top, base Z 43.18; archived), so the shaft base is at Z 44.18.
- Cube handle: narrow 11.5 x 11.5 x 27 mm cube (26 Nov revision for the metal joystick, not printed yet), front hole
  (nearest the push face), push face 2.05 mm from the shaft axis; cube shaft z 73.45-100.45 (world 117.63-144.63, top 0.1 mm below
  where the 15.1 mm cube's was). The push is taken at world Z 137.18 (shaft z 93.0), where the paw met the 15.1 mm
  cube (its mid-height), not at the tall cube's mid-height, so the lever ratios do not move with the cube height.
- Constrainer: lower 10 mm is a socket (inner 32 mm) over the frame -> spans Z 15.41-71.41; walls 6 mm above the
  socket (inner +-13); top plate Z 68.41-71.41 with the 4 mm slot from X -2 to 17; home wall has an arch 16 mm wide
  (straight to Z 55.41, radius 8, top Z 63.41), cut square to Z 68.41 in the window revision.
- Pivot: inside the body, not modelled; mid-body (component z 5.77) by default, component z 2-10 tested.
"""
import csv
import os
import struct

import numpy as np

from ledex_geometry import LEDEX, plunger_dims  # noqa: F401  (re-exported for the CAD and rig scripts)

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CAD = os.path.join(ROOT, "mechanical")
OUT_RES = os.path.join(HERE, "results", "rig")

# ------------------------------------------------------------------ joystick holder and component
HOLDER_BASE_T = 5.0
HOLDER_TOP = 25.41
HOLDER_SQUARE = 31.82
HOLDER_BASE = (86.0, 31.82)          # along Y, along X
COMP_BODY_H, COMP_BODY_D, COMP_FLANGE_D, COMP_TOP = 11.53, 25.3, 29.75, 29.3
COMP_Z0 = HOLDER_TOP - COMP_BODY_H   # body bottom above the breadboard

# ------------------------------------------------------------------ shaft and cube (lever coordinates)
SHAFT_LIFT = 1.0                                # metal joystick on its screw: 1 mm above the stub top (user, 26 Nov)
SHAFT_BASE = COMP_Z0 + COMP_TOP + SHAFT_LIFT    # Z 44.18 (the printed shaft's cone sat on the stub top, Z 43.18)
SHAFT_STL = "joystick/joystick_metal_80mm.stl"
SHAFT_LEN = 80.0
SHAFT_R = 2.74 / 2                              # arm radius (at the constrainer slot, the collar and the cube)
SHAFT_BASE_R, SHAFT_ARM_Z = 6.35 / 2, 10.5      # base radius; the arm is straight above the 2.5 mm transition
SHAFT_G = 1.6                                   # measured mass (aluminium, ~2.3 g/cm^3 over the solid model)
SHAFT_E_MPA = 69e3                              # aluminium Young's modulus (PLA ~3.5e3)
CUBE_STL = "joystick-handle-cube/joystick_handle_cube_11p5_h27_d2p9_dp8.stl"   # 11.5 x 11.5 x 27 mm, the cube in use
CUBE_H, CUBE_HOLE_D, CUBE_HOLE_DEPTH = 27.0, 2.9, 8.0   # height; ball-ended hole diameter and depth to the tip apex
CUBE_STL_Z0 = -1.5                             # cube bottom face in its STL frame (make_handle_cube.py)
# Shaft z of the cube STL origin: the shaft end sits level with the centre of the hole's ball end (the same rule gave
# 88.9 for the 10 mm cube, 3.2 x 3.2 mm holes). Not measured on the rig; printed holes come out slightly small.
CUBE_MOUNT = SHAFT_LEN - (CUBE_STL_Z0 + CUBE_HOLE_DEPTH - CUBE_HOLE_D / 2)
CUBE_Z = (CUBE_MOUNT + CUBE_STL_Z0, CUBE_MOUNT + CUBE_STL_Z0 + CUBE_H)
HANDLE_WORLD_Z = 137.18                        # paw contact: the 15.1 mm cube's mid-height on the printed shaft
HANDLE_Z = round(HANDLE_WORLD_Z - SHAFT_BASE, 3)   # push taken here (shaft z 93.0), inside the cube's push face
HOLES = (("hole y 0.55", 2.05), ("hole y 4.25", 5.75), ("hole y 7.95", 9.45))  # (name, push-face offset mm)
CUBE_HOLE = 0                                  # shaft in the front hole (nearest the push face, the mouse side)
CUBE_HOLE_Y = float(HOLES[CUBE_HOLE][0].split()[-1])   # that hole's y in the cube STL (STL y runs along the push axis)
FACE = HOLES[CUBE_HOLE][1]

# ------------------------------------------------------------------ pivot
PIVOT_COMP_Z = COMP_BODY_H / 2
PIVOT_COMP_RANGE = (2.0, 10.0)
PIVOT_DEPTH = round(SHAFT_BASE - (COMP_Z0 + PIVOT_COMP_Z), 3)
PIVOT_DEPTHS = tuple(round(SHAFT_BASE - (COMP_Z0 + z), 3) for z in (PIVOT_COMP_RANGE[1], PIVOT_COMP_Z,
                                                                       PIVOT_COMP_RANGE[0]))   # low / mid / high

# ------------------------------------------------------------------ constrainer
CON_Z0 = HOLDER_TOP - 10.0
CON_OUTER, CON_INNER_SOCKET, CON_INNER = 19.0, 16.0, 13.0
CON_TOP = (CON_Z0 + 53.0, CON_Z0 + 56.0)
SLOT = (-2.0, 17.0)
SLOT_W = 4.0
SLOT_Z = sum(CON_TOP) / 2 - SHAFT_BASE        # slot mid-plane on the shaft (lever z)
SLOT_HOME_X = SLOT[0] + SHAFT_R               # shaft centre at the home stop (X at the slot)
SLOT_FAR_X = SLOT[1] - SHAFT_R
ARCH_HALF_W, ARCH_R = CON_INNER, 8.0          # original arch half-width 8, radius 8; wide window = full cavity width
ARCH_SPRING = CON_Z0 + 40.0                   # original part: straight sides end, semicircle centre (world Z)
ARCH_BOTTOM = HOLDER_TOP                      # the holder frame fills the opening below this
# Revision used here: the home wall is open over the full cavity width (+-13) from the socket top (ARCH_BOTTOM)
# up to the cavity ceiling (wide-window revision STEP/STL, make_wide_window.py).
CON_WINDOW_FILE = "joystick_1d_axis_constrainer_38x38x56_ledex_wide_window"
WINDOW_TOP = CON_TOP[0]
ARCH_TOP = WINDOW_TOP

# ------------------------------------------------------------------ washers (target option)
WASHER_RI, WASHER_RO, WASHER_T, N_WASHERS = 1.6, 4.5, 0.8, 10
WASHER_SEAT = None                            # shaft z where the shaft radius equals WASHER_RI (set below the profile)

# ------------------------------------------------------------------ Ledex 195224-230 (ledex_geometry.py)
HOLDER_H_RANGE = (38.0, 78.0)                 # adjustable Ledex holder: axis height above the breadboard
NUT_T = 3.5                                   # M14 x 1.5 thin mounting nut (assumed; check the supplied nut)
PLATE_T = 5.0                                 # carriage plate the boss passes through
CLEARANCE = 1.0                               # minimum gap kept between moving or adjustable parts and the CAD

# ------------------------------------------------------------------ plunger link (collar on the 3 mm shaft)
ATTACH_R = 6.0                                # collar pin from the shaft axis, home side (room for the link end in the fork)
LINK = 14.0                                   # pin-to-pin link length
PIN_FROM_TIP = LEDEX["hole_from_tip"]         # the plunger's own cross hole
PIN_D = 2.5                                   # pin through the plunger cross hole and the collar clevis
COLLAR_H = 6.0
LINK_Z_MIN = SHAFT_ARM_Z + COLLAR_H / 2       # collar (pin at its mid-height) on the straight 2.74 mm arm
LINK_Z_MAX = min(WINDOW_TOP - LEDEX["plunger_r"],                  # plunger under the window top
                 WINDOW_TOP - COLLAR_H / 2) - CLEARANCE - SHAFT_BASE  # collar under the cavity ceiling
LINK_Z_REC = 16.5                             # recommended link height (shaft z): Ledex axis Z 60.68, as on the rig


def world_z(z_shaft):
    return np.asarray(z_shaft) + SHAFT_BASE


def shaft_z(z_world):
    return np.asarray(z_world) - SHAFT_BASE


def rotate(px, pz, d_p, th):
    """Point (px, pz) of the rigid shaft (lever coordinates) after a tilt th (rad) toward +x about (0, -d_p)."""
    h = pz + d_p
    return px * np.cos(th) + h * np.sin(th), -d_p - px * np.sin(th) + h * np.cos(th)


def tilt_for_push(push, d_p, face=FACE):
    """Tilt that moves the push-face point at cube mid-height forward by push (mm, may be negative); exact."""
    th = np.linspace(np.radians(-10), np.radians(35), 45001)
    x, _ = rotate(-face, HANDLE_Z, d_p, th)
    x0, _ = rotate(-face, HANDLE_Z, d_p, 0.0)
    return np.interp(push, x - x0, th)


def push_for_tilt(th, d_p, face=FACE):
    x, _ = rotate(-face, HANDLE_Z, d_p, th)
    x0, _ = rotate(-face, HANDLE_Z, d_p, 0.0)
    return x - x0


def stop_push(d_p, slot_home_x=SLOT_HOME_X):
    """Push at the cube (relative to the vertical shaft) where the shaft touches the slot's home end."""
    th = np.arcsin(slot_home_x / (SLOT_Z + d_p))
    return float(push_for_tilt(th, d_p))


def max_push(d_p):
    th = np.arcsin(SLOT_FAR_X / (SLOT_Z + d_p))
    return float(push_for_tilt(th, d_p))


def _shaft_profile():
    """(z, r) outline of the metal joystick from its generator (base, transition arc, arm, tip)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("make_joystick_metal",
                                                  os.path.join(CAD, "joystick", "make_joystick_metal.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return tuple((z, r) for r, z in mod.profile())


SHAFT_PROFILE = _shaft_profile()


def shaft_radius(z):
    zz, rr = np.array(SHAFT_PROFILE).T
    return np.interp(z, zz, rr, left=0.0, right=0.0)


def _washer_seat():
    """Lowest shaft z on the transition where the radius has fallen to the washer hole radius."""
    zz = np.linspace(SHAFT_ARM_Z - 2.5, SHAFT_ARM_Z, 2001)
    return float(zz[np.argmax(shaft_radius(zz) <= WASHER_RI)])


WASHER_SEAT = round(_washer_seat(), 2)


def arm_deflection_mm(force_gf, z_hold=LINK_Z_REC, z_push=HANDLE_Z, E_mpa=SHAFT_E_MPA, d=2 * SHAFT_R):
    """Bending of the arm at the cube when it is held at z_hold (the collar) and pushed at z_push: a cantilever of
    a round rod (the cube itself taken as rigid)."""
    L = z_push - z_hold
    I = np.pi * d ** 4 / 64
    return force_gf * 9.81e-3 * L ** 3 / (3 * E_mpa * I)


def arch_clear(z_axis, r):
    """True where a disc of radius r centred on the axis (Y = 0, world Z z_axis) passes through the window."""
    z_axis = np.asarray(z_axis, float)
    return (r <= ARCH_HALF_W) & (z_axis - r >= ARCH_BOTTOM) & (z_axis + r <= WINDOW_TOP)


# ------------------------------------------------------------------ CAD meshes
def read_stl(path):
    """Triangles (n, 3, 3) from an ASCII or binary STL."""
    b = open(path, "rb").read()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        v = [list(map(float, l.split()[1:4])) for l in b.decode(errors="ignore").splitlines()
             if l.strip().startswith("vertex")]
        return np.array(v).reshape(-1, 3, 3)
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(-1, 3, 3).astype(float)


def _swap(t, dx=0.0, dz=0.0):
    """STL (x, y, z) -> world (y + dx, -x, z + dz): the parts' own y axis is the push axis."""
    return np.stack([t[..., 1] + dx, -t[..., 0], t[..., 2] + dz], axis=-1)


# name: (file under CAD, mapping to world at the vertical shaft, moves with the shaft)
PARTS = {
    "holder": ("joystick-holder/joystick_holder.stl", lambda t: _swap(t), False),
    "component": ("TS-1D1S00A-1294_stripped/TS-1D1S00A-1294_stripped.stl", lambda t: _swap(t, dz=COMP_Z0), False),
    "constrainer": ("joystick-1d-axis-constrainer/" + CON_WINDOW_FILE + ".stl",
                    lambda t: _swap(t, dz=CON_Z0), False),
    "shaft": (SHAFT_STL, lambda t: t + np.array([0.0, 0.0, SHAFT_BASE]), True),
    "cube": (CUBE_STL,
             lambda t: _swap(t, dx=-CUBE_HOLE_Y, dz=CUBE_MOUNT + SHAFT_BASE), True),
}


def part_mesh(name):
    rel, f, _ = PARTS[name]
    return f(read_stl(os.path.join(CAD, rel)))


def tilt_world(t, d_p, th):
    """Rotate world triangles of a shaft-mounted part by th about the pivot axis (along Y)."""
    x, z = rotate(t[..., 0], t[..., 2] - SHAFT_BASE, d_p, th)
    return np.stack([x, t[..., 1], z + SHAFT_BASE], axis=-1)


def slice_mesh(t, axis, value):
    """Segments (m, 2, 3) where the plane coord[axis] = value cuts the triangles."""
    d = t[:, :, axis] - value
    out = []
    for tri, dd in zip(t, d):
        if (dd > 0).all() or (dd < 0).all():
            continue
        pts = []
        for i in range(3):
            j = (i + 1) % 3
            if dd[i] == 0:
                pts.append(tri[i])
            elif dd[i] * dd[j] < 0:
                pts.append(tri[i] + dd[i] / (dd[i] - dd[j]) * (tri[j] - tri[i]))
        if len(pts) >= 2:
            out.append(pts[:2])
    return np.array(out).reshape(-1, 2, 3)


def stackup():
    d = PIVOT_DEPTH
    rows = [
        ("holder base top", HOLDER_BASE_T, "world Z"),
        ("holder frame top (component flange seat)", HOLDER_TOP, "world Z"),
        ("component body bottom", COMP_Z0, "world Z"),
        ("pivot (mid-body; tested component z 2-10)", SHAFT_BASE - d, "world Z"),
        ("shaft base", SHAFT_BASE, "world Z"),
        ("constrainer bottom (socket ledge rests on the frame top)", CON_Z0, "world Z"),
        ("washer tower (10 x M3 on the base transition)", world_z(WASHER_SEAT), "world Z, to %.2f" % world_z(WASHER_SEAT + 8)),
        ("window top (home wall opening)", WINDOW_TOP, "world Z"),
        ("constrainer slot plate", CON_TOP[0], "world Z, to %.2f" % CON_TOP[1]),
        ("cube push contact", world_z(HANDLE_Z), "world Z"),
        ("pivot depth below the shaft base", d, "mm (%.2f-%.2f)" % (PIVOT_DEPTHS[0], PIVOT_DEPTHS[2])),
        ("cube (bottom to top)", world_z(CUBE_Z[0]), "world Z, to %.2f" % world_z(CUBE_Z[1])),
        ("shaft tip", world_z(SHAFT_LEN), "world Z"),
        ("plunger-link pin (recommended)", world_z(LINK_Z_REC), "world Z (Ledex axis)"),
        ("home stop at the cube (vs vertical shaft)", stop_push(d), "mm push"),
        ("lateral play in the slot", SLOT_W - 2 * SHAFT_R, "mm"),
        ("arm bending at the cube, 40 gf, held at the collar", arm_deflection_mm(40.0), "mm (old PLA 3 mm shaft %.1f)"
         % arm_deflection_mm(40.0, z_hold=17.5, z_push=94.0, E_mpa=3.5e3, d=3.0)),
        ("slot limit at the cube", max_push(d), "mm push"),
        ("tilt for a 15 mm push", np.degrees(tilt_for_push(15.0, d)), "deg"),
    ]
    return rows


def main():
    os.makedirs(OUT_RES, exist_ok=True)
    rows = stackup()
    path = os.path.join(OUT_RES, "stackup.csv")
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["item", "value_mm", "note"])
        for name, v, note in rows:
            w.writerow([name, "%.2f" % v, note])
    for name, v, note in rows:
        print("{:<46} {:8.2f}  {}".format(name, v, note))
    for name in PARTS:
        t = part_mesh(name).reshape(-1, 3)
        print("{:<12} X {:7.2f}..{:7.2f}  Y {:7.2f}..{:7.2f}  Z {:7.2f}..{:7.2f}".format(
            name, t[:, 0].min(), t[:, 0].max(), t[:, 1].min(), t[:, 1].max(), t[:, 2].min(), t[:, 2].max()))
    print("wrote", os.path.relpath(path, HERE))


if __name__ == "__main__":
    main()
