"""Narrow rounded-cube push handle (11.5 mm wide). Needs cadquery (e.g. a throwaway venv: pip install cadquery).

Coordinates match the earlier exports: x across the cube, y along the push axis, z vertical with the bottom face
at z = -1.5. Three blind holes open in the bottom face for the shaft (front hole = y 0.55, nearest the mouse).
Each hole is a cylinder with a hemispherical (ball-end) tip; "depth" below is to the tip apex.

Metal-joystick revisions (80 mm joystick, 2.74-2.75 mm arm, rounded tip): 27 mm tall, holes 8 mm deep. The top is at
the same height as the 15.1 mm cube's on the printed 89 mm shaft (world Z 144.73; simulations/ledex_femm/rig_geometry.py).
The first print (d3.1, 26 Nov) fit loosely on the arm (user, 27 Nov), so d3.0 and d2.9 were added (27 Nov). d2.9 is the
one the user ended up using (1 Dec); the d3.1 and d3.0 files are in archive/joystick-handle-cube/. d2.9 still sits too loosely
on the arm (user, 1 Dec), so d2.8 and d2.75 were added (1 Dec). Only the hole diameter differs.

    python make_handle_cube.py                 # writes CURRENT (d2.9, the one in use and the one the rig model uses)
    python make_handle_cube.py NAME [NAME ...] # writes the named revisions
    python make_handle_cube.py --check-old     # rebuilds h14p1 (d3.2, depth 3.2) and compares to its archived STEP
    python make_handle_cube.py --check-h15p1   # rebuilds h15p1 (d3.3, depth 4.2) and compares to its archived STEP
"""
import os
import sys
import cadquery as cq

ARCHIVE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "archive", "joystick-handle-cube")

W, Y0, Y1, Z0 = 11.5, -1.5, 10.0, -1.5
R_CORNER, R_TOP, R_BOTTOM = 3.0, 2.5, 0.1
HOLE_Y = (0.55, 4.25, 7.95)


def hole_tool(y, d, depth):
    r = d / 2
    zc = Z0 + depth - r
    return (cq.Workplane("XZ").moveTo(0, Z0 - 1).lineTo(r, Z0 - 1).lineTo(r, zc)
            .threePointArc((r * 0.7071067811865476, zc + r * 0.7071067811865476), (0, zc + r)).close()
            .revolve(360, (0, 0, 0), (0, 1, 0)).translate((0, y, 0)))


def build(height, hole_d, hole_depth):
    L = Y1 - Y0
    b = (cq.Workplane("XY").workplane(offset=Z0).center(0, (Y0 + Y1) / 2)
         .rect(W, L).extrude(height))
    b = b.edges("|Z").fillet(R_CORNER)
    b = b.faces("<Z").edges().fillet(R_BOTTOM)
    b = b.faces(">Z").edges().fillet(R_TOP)
    for y in HOLE_Y:
        b = b.cut(hole_tool(y, hole_d, hole_depth))
    return b


REVISIONS = {   # name: (height, hole diameter, hole depth)
    "joystick_handle_cube_11p5_h14p1": (14.1, 3.2, 3.2),
    "joystick_handle_cube_11p5_h15p1_d3p3_dp4p2": (15.1, 3.3, 4.2),
    "joystick_handle_cube_11p5_h27_d3p1_dp8": (27.0, 3.1, 8.0),     # metal joystick, printed 26 Nov: loose fit (archived)
    "joystick_handle_cube_11p5_h27_d3p0_dp8": (27.0, 3.0, 8.0),     # metal joystick, 27 Nov, not used (archived)
    "joystick_handle_cube_11p5_h27_d2p9_dp8": (27.0, 2.9, 8.0),     # metal joystick, 27 Nov, the one in use (1 Dec), still loose
    "joystick_handle_cube_11p5_h27_d2p8_dp8": (27.0, 2.8, 8.0),     # metal joystick, 1 Dec, not printed yet
    "joystick_handle_cube_11p5_h27_d2p75_dp8": (27.0, 2.75, 8.0),   # metal joystick, 1 Dec, not printed yet
}
CURRENT = "joystick_handle_cube_11p5_h27_d2p9_dp8"


def check(name):
    old = cq.importers.importStep(os.path.join(ARCHIVE, name + ".step")).val()
    new = build(*REVISIONS[name]).val()
    print(name, "archived", old.Volume(), "rebuild", new.Volume(),
          "old-new", old.cut(new).Volume(), "new-old", new.cut(old).Volume())


if __name__ == "__main__":
    if "--check-old" in sys.argv:
        check("joystick_handle_cube_11p5_h14p1")
        sys.exit()
    if "--check-h15p1" in sys.argv:
        check("joystick_handle_cube_11p5_h15p1_d3p3_dp4p2")
        sys.exit()
    here = os.path.dirname(os.path.abspath(__file__))
    for name in sys.argv[1:] or [CURRENT]:
        s = build(*REVISIONS[name])
        bb = s.val().BoundingBox()
        print(name, "volume", s.val().Volume(), "size", round(bb.xlen, 3), round(bb.ylen, 3), round(bb.zlen, 3))
        cq.exporters.export(s, os.path.join(here, name + ".step"))
        cq.exporters.export(s, os.path.join(here, name + ".stl"), tolerance=0.005, angularTolerance=0.05)
