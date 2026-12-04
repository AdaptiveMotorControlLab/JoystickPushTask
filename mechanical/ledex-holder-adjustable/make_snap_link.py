"""Snap-on plunger link with no play at any joint: link (3 preload versions), plunger pin (3 press-fit versions) and a
collar with a moulded axle. Needs cadquery (e.g. a throwaway venv: pip install cadquery).

    python make_snap_link.py        # writes the STEP + STL files next to this script

Why (1 Dec 2026): the 1 Nov link (link_bar + two loose pins through 2.9 mm printed holes) had play at every pin, and
with pieces of q-tip stick as pins the joystick moved freely before it picked up the plunger. Here every joint is
preloaded and nothing needs screws or loose pins:

- plunger_pin_press{2p55,2p65,2p75}: a printed pin pushed into the plunger's own cross hole (2.5/2.6 mm, 4.76 mm from
  the tip). Its first 2.45 mm under the head is a press fit in the near cheek (three diameters: keep the one that
  needs a firm push); the rest is a smooth 2.3 mm seat that crosses the 2.5 mm tip slot. It stays in the plunger.
- link_collar_axle (and _d2p20 / _d2p10 / _d2p00, engraved 22 / 21 / 20 on the set-screw boss): the link collar of make_ledex_holder.py (Ø9 x 6 mm ring, 3.45 mm bore, M2 set screw on +Y,
  fork on the home side) with a 2.3 mm axle moulded across the fork gap at the old pin position (6 mm from the shaft
  axis) instead of the 2.9 mm pin hole. The 2.3 mm axle (printed lying across the gap) came out tight in the hook
  (friction), while the 2.3 mm pin seat (printed standing) was a perfect fit (user, 3 Dec), hence the thinner axles.
  The hook seats any axle in its wall-roof corner, so a thinner axle sits further into it and gets less preload:
  about 0.12 mm (one link number) less per 0.1 mm of diameter, before print error.
- snap_link_pre{0p00,0p10,0p20,0p30,0p40}: 14 mm link (axle to axle, as before) with a downward-opening hook at each end. Each
  hook holds its axle in the corner between a rigid outer wall and a flat roof; a 0.8 mm finger on the inner side
  has a 30 deg bump that presses the axle into that corner and keeps it from dropping out. The three versions differ
  only in how far the bump reaches into the axle (nominal preload 0.00-0.40 mm), engraved on the bar as 00-40.
  The bump apex stays at the same place, so all snap on with the same finger deflection (0.45 mm); from 0.30 up the
  axle meets the bump at its apex rather than on its face, and the finger stays bent nearly as far as when snapping. In tension (the push
  drawing the plunger out, or the Ledex pulling it in) both axles bear on the rigid walls; only the small compression
  on the return (plunger friction) goes through the fingers. Push the link down onto both axles; pull it up to remove.

Frames (mm):
- snap link, use frame (the clearance checks): x from the plunger pin (0) to the collar axle (LINK), y across
  (thickness 2.0, centred), z up, both axle centres at z 0. Exported lying flat for printing: (x, y, z) -> (x, -z, y).
- collar: as link_collar (shaft axis = z, fork toward -x, mid-height z 0); printed on its end face as exported.
- pin: print frame, axis +z, head on the bed (z 0-0.8). On the plunger the head sits against the -Y side.
"""
import math
import os

import cadquery as cq

HERE = os.path.dirname(os.path.abspath(__file__))

LINK = 14.0                 # axle to axle, as rig_geometry.LINK (the clearance and force models are unchanged)
ATTACH_R = 6.0              # collar axle from the shaft axis, home side (rig_geometry.ATTACH_R)
SEAT_D = 2.3                # the two axles: pin seat and collar axle
R = SEAT_D / 2
T = 2.0                     # link thickness (plunger slot 2.5 +-0.3, collar fork gap 2.6)

# hook (local u: + outward, away from the other hook; z up from the axle centre)
GAP = 0.15                  # axle to the finger's inner face at the axle's equator
FINGER_T = 0.8
SLIT = 0.5                  # printable slits that free the finger
WALL_T = 1.3
Z_BOT, Z_FINGER_BOT = -1.9, -2.2
Z_TOP, Z_ROOT, Z_BAR0 = 5.5, 4.3, 2.0
BUMP_BETA = math.radians(30)    # retaining face normal, below horizontal
BUMP_APEX_U = -0.70             # 0.45 mm of the bump overlaps the axle's path: what the finger springs over
LEAD = math.radians(35)         # lead-in ramp below the bump, from vertical
PRELOADS = (0.00, 0.10, 0.20, 0.30, 0.40)
LABEL_H, LABEL_DEPTH = 2.4, 0.4   # preload in hundredths (00, 10, ...) engraved on the bar's top face as printed

# collar (same as make_ledex_holder.collar, pin hole replaced by the axle)
COLLAR_H, COLLAR_R, BORE_D = 6.0, 4.5, 3.45
FORK_GAP, M2_PILOT = 2.6, 1.8
COLLAR_AXLE_DS = (2.2, 2.1, 2.0)   # thinner axles: the 2.3 one prints oversize lying across the gap (user, 3 Dec)
GAP_END_X = -2.8            # fork gap end toward the shaft (-3.0 on the old collar): room for the hook to turn ~20 deg

# pin (print frame)
HEAD_D, HEAD_T = 3.6, 0.8
PRESS_L = 2.45              # head underside (y -3.70 on the plunger) to the slot face (y -1.25)
PIN_SHANK = 7.1             # tip at y +3.4, inside the far cheek
PRESS_DS = (2.55, 2.65, 2.75)


def tag(v):
    return ("%.2f" % v).replace(".", "p")


def prism(pts, t=T):
    """Polygon in the x-z plane, extruded symmetrically along y."""
    return cq.Workplane("XZ").polyline(pts).close().extrude(t / 2, both=True)


def box(x0, x1, y0, y1, z0, z1):
    return cq.Workplane("XY").box(x1 - x0, y1 - y0, z1 - z0, centered=False).translate((x0, y0, z0))


def hook_polys(preload):
    """Hook outline as polygons in local (u, z); u > 0 is outward (rigid wall side)."""
    fi = -(R + GAP)                       # finger inner face
    fo = fi - FINGER_T                    # finger outer face
    cb, sb = math.cos(BUMP_BETA), math.sin(BUMP_BETA)
    # retaining face: tangent to a circle of radius R - preload about the axle centre, normal at BUMP_BETA below
    # horizontal toward the finger side:  -u cos b - z sin b = R - preload
    z_face = lambda u: (-(R - preload) - u * cb) / sb
    za = z_face(BUMP_APEX_U)
    z_ramp = za - (BUMP_APEX_U - fi) / math.tan(LEAD)
    assert z_ramp > Z_FINGER_BOT + 0.1 and z_face(fi) < R - 0.3
    wall = [(R, R), (R, Z_BOT + 0.7), (R + 0.7, Z_BOT), (R + WALL_T - 0.4, Z_BOT), (R + WALL_T, Z_BOT + 0.5),
            (R + WALL_T, Z_TOP), (R, Z_TOP)]
    roof = [(fi + SLIT, R), (R + 0.01, R), (R + 0.01, Z_TOP), (fi + SLIT, Z_TOP)]
    cap = [(fo - SLIT, Z_ROOT), (fi + SLIT + 0.01, Z_ROOT), (fi + SLIT + 0.01, Z_TOP), (fo - SLIT, Z_TOP)]
    finger = [(fo, Z_FINGER_BOT + 0.3), (fo + 0.3, Z_FINGER_BOT), (fi, Z_FINGER_BOT), (fi, Z_ROOT + 0.01),
              (fo, Z_ROOT + 0.01)]
    bump = [(fi - 0.01, z_face(fi)), (BUMP_APEX_U, za), (fi - 0.01, z_ramp)]
    return [wall, roof, cap, finger, bump], dict(apex_z=za, ramp_z=z_ramp, face_top_z=z_face(fi))


def snap_link(preload):
    polys, info = hook_polys(preload)
    s = None
    for cx, sgn in ((0.0, -1.0), (LINK, 1.0)):           # plunger hook (outward = -x), collar hook (outward = +x)
        for p in polys:
            q = prism([(cx + sgn * u, z) for u, z in p])
            s = q if s is None else s.union(q)
    reach = R + GAP + FINGER_T + SLIT                    # cap's inner end, from the axle
    s = s.union(prism([(reach - 0.1, Z_BAR0), (LINK - reach + 0.1, Z_BAR0), (LINK - reach + 0.1, Z_TOP),
                       (reach - 0.1, Z_TOP)]))
    s = s.clean()
    label = "%02d" % round(preload * 100)
    # engraved into the +y face, which is the top as printed; plane normal +y, local y = -z, so the label reads
    # upright from above on the print bed
    plane = cq.Plane(origin=(LINK / 2 + 1.5, T / 2, (Z_BAR0 + Z_TOP) / 2), xDir=(1, 0, 0), normal=(0, 1, 0))
    text = cq.Workplane(plane).text(label, LABEL_H, -LABEL_DEPTH, halign="center", valign="center", kind="bold")
    return s.cut(text).clean(), info


def rest_deflection(preload):
    """How far the seated axle pushes the finger out: largest overlap, along u, of the bump's retaining face with the
    axle circle (the face runs from the finger's inner face to the apex)."""
    face = hook_polys(preload)[0][-1][:2]
    (u0, z0), (u1, z1) = face
    best = 0.0
    for i in range(201):
        u, z = u0 + (u1 - u0) * i / 200, z0 + (z1 - z0) * i / 200
        if abs(z) < R:
            best = max(best, u + math.sqrt(R * R - z * z))
    return best


def collar_axle(axle_d=SEAT_D, label=None):
    h = COLLAR_H / 2
    s = cq.Workplane("XY").circle(COLLAR_R).extrude(COLLAR_H).translate((0, 0, -h))
    s = s.union(box(-ATTACH_R - 3.5, -2.5, -3.5, 3.5, -h, h))                 # fork lug
    s = s.union(box(-2.5, 2.5, 2.0, 6.5, -h, h))                              # set-screw boss
    s = s.cut(cq.Workplane("XY").circle(BORE_D / 2).extrude(COLLAR_H + 2).translate((0, 0, -h - 1)))
    s = s.cut(box(-ATTACH_R - 4, GAP_END_X, -FORK_GAP / 2, FORK_GAP / 2, -h - 1, h + 1))
    s = s.cut(cq.Workplane("XZ").circle(M2_PILOT / 2).extrude(-8))              # M2 pilot along +y
    axle = cq.Workplane("XZ").center(-ATTACH_R, 0).circle(axle_d / 2).extrude(FORK_GAP / 2 + 0.6, both=True)
    s = s.union(axle).clean()
    if label:                                    # engraved on the set-screw boss's top face, reads from above
        plane = cq.Plane(origin=(0, 4.4, h), xDir=(1, 0, 0), normal=(0, 0, 1))
        s = s.cut(cq.Workplane(plane).text(label, LABEL_H * 0.9, -LABEL_DEPTH, halign="center", valign="center",
                                           kind="bold")).clean()
    return s


def plunger_pin(press_d):
    z1 = HEAD_T + PRESS_L
    pts = [(0, 0), (HEAD_D / 2, 0), (HEAD_D / 2, HEAD_T), (press_d / 2, HEAD_T), (press_d / 2, z1 - 0.2),
           (R, z1), (R, HEAD_T + PIN_SHANK - 0.4), (R - 0.4, HEAD_T + PIN_SHANK), (0, HEAD_T + PIN_SHANK)]
    return cq.Workplane("XZ").polyline(pts).close().revolve(360, (0, 0, 0), (0, 1, 0))


def export(shape, name):
    cq.exporters.export(shape, os.path.join(HERE, name + ".step"))
    cq.exporters.export(shape, os.path.join(HERE, name + ".stl"), tolerance=0.005, angularTolerance=0.05)
    bb = shape.val().BoundingBox()
    print("{:28s} volume {:6.1f} mm3  size {:.2f} x {:.2f} x {:.2f} mm".format(
        name, shape.val().Volume(), bb.xlen, bb.ylen, bb.zlen))


def main():
    for p in PRELOADS:
        s, info = snap_link(p)
        print("preload {:.2f}: bump apex z {:.2f}, retaining face from z {:.2f}, lead-in to z {:.2f}, "
              "finger pushed out {:.2f} mm when seated".format(p, info["apex_z"], info["face_top_z"], info["ramp_z"],
                                                              rest_deflection(p)))
        export(s.rotate((0, 0, 0), (1, 0, 0), 90), "snap_link_pre" + tag(p))
    for d in PRESS_DS:
        export(plunger_pin(d), "plunger_pin_press" + tag(d))
    export(collar_axle(), "link_collar_axle")
    for d in COLLAR_AXLE_DS:
        export(collar_axle(d, "%02d" % round(d * 10)), "link_collar_axle_d" + tag(d))


if __name__ == "__main__":
    main()
