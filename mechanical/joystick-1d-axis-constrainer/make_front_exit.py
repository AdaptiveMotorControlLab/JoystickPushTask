"""Front-exit revisions of the wide-window 1D-axis constrainer, so it can come off without taking the cube off.

Cuts into the wide-window part (joystick_1d_axis_constrainer_38x38x56_ledex_wide_window.step, on the rig):
- the 4 mm slot in the top plate continues through the front edge (it ended at world X 17, 2 mm short of the edge)
  and on down the front wall (the wall opposite the Ledex) as a 4 mm slit;
- a wider front window (17 mm) at the bottom of the front wall, from the bottom of the socket ring up to
  WINDOW_TOP (part z), for the collar and the cube; the slit runs from it up to the top plate;
- a notch in the home-side socket ring (11 mm wide, part z 0-10) under the existing home window, so the plunger and
  its pin head pass the ring.
Variants (part z of the window top; the box is 56 mm tall, the top plate is z 53-56):
  front_slit   28  the user's layout: slit on the upper half of the front face, window on the lower half
  front_exit   53  window up to the top plate, slit only through the top plate (first version, 1 Dec)
To take it off: push the joystick all the way forward and hold it, lift the constrainer straight up; the arm leaves
through the slit, the plunger through the home side. ../ledex-holder-adjustable/check_snap_link.py checks the lift
with the real meshes.

The slot no longer has a far end, so the forward stop at ~36.6 mm push (cube) is gone; the next stop is whatever the
shaft or collar meets first (the collar on the slit part of the front wall, or the joystick's own limit). Slot width,
home stop, walls and socket are unchanged.

Run with a venv that has cadquery + numpy:  python make_front_exit.py [variant ...]   (default: all; writes next to
this script). Part frame: part y = world X (push), part x = -world Y, part z = world Z - CON_Z0 (rig_geometry.py).
"""
import os
import sys

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "simulations", "ledex_femm"))
import rig_geometry as rg  # noqa: E402

SRC = os.path.join(HERE, rg.CON_WINDOW_FILE + ".step")
BASE = "joystick_1d_axis_constrainer_38x38x56_ledex_"
VARIANTS = {"front_slit": 28.0, "front_exit": 53.0}
FRONT_HALF_W = 8.5          # front window half-width (world Y): collar and set-screw boss reach +6.5, the cube +-5.75
NOTCH_HALF_W = 5.5          # home socket-ring notch: plunger radius 3.91, pin head out to 4.5 on one side
TOP = rg.CON_TOP[1] - rg.CON_Z0          # part z 56
SOCKET_H = rg.ARCH_BOTTOM - rg.CON_Z0    # part z 10, top of the socket ring


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def build(src, window_top):
    w = rg.SLOT_W / 2
    slit = box(-w, w, rg.SLOT[1] - 1.0, rg.CON_OUTER + 1.0, window_top - 1.0, TOP + 1.0)   # top plate + front wall
    front = box(-FRONT_HALF_W, FRONT_HALF_W, rg.CON_INNER - 0.5, rg.CON_OUTER + 1.0, -1.0, window_top)
    notch = box(-NOTCH_HALF_W, NOTCH_HALF_W, -rg.CON_OUTER - 1.0, -rg.CON_INNER_SOCKET + 0.5, -1.0, SOCKET_H + 0.5)
    return src.cut(slit).cut(front).cut(notch).clean()


def main():
    src = cq.importers.importStep(SRC)
    v0 = src.val().Volume()
    for name in sys.argv[1:] or VARIANTS:
        shape = build(src, VARIANTS[name])
        out = os.path.join(HERE, BASE + name)
        cq.exporters.export(shape, out + ".step")
        cq.exporters.export(shape, out + ".stl", tolerance=0.01, angularTolerance=0.1)
        v = shape.val().Volume()
        print("{}: window top part z {:.0f}, volume {:.0f} mm3 (wide window {:.0f}, removed {:.0f})".format(
            BASE + name, VARIANTS[name], v, v0, v0 - v))


if __name__ == "__main__":
    main()
