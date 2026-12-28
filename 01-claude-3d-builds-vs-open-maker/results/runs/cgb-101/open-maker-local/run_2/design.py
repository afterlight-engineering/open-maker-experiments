from build123d import *
import math

PARAMS = {
    "bore": {"value": 40, "min": 30, "max": 44, "step": 0.1, "label": "Large bore"},
    "small_bore": {"value": 28, "min": 16, "max": 32, "step": 0.1, "label": "Small bore"},
    "cbore": {"value": 35, "min": 33, "max": 42, "step": 0.1, "label": "Counterbore"},
    "bolt": {"value": 12, "min": 8, "max": 14, "step": 0.1, "label": "Corner bolt holes"},
    "tap": {"value": 10.2, "min": 8, "max": 11.8, "step": 0.1, "label": "M12 tapping holes"},
}

# Origin: axis of the large bore, on the open underside.
MID = -40
SMALL = (-60, 15)
BOSSES = [(-97, 60), (17, 60), (-97, -60), (17, -60)]
LOW = (Align.CENTER, Align.CENTER, Align.MIN)


def outline(dia, half, r):
    s = Pos(MID, 0) * Circle(dia / 2) & Pos(MID, 0) * Rectangle(dia + 20, 2 * half)
    corners = [v for v in s.vertices() if abs(v.Y) > half - 1]
    return fillet(corners, r)


def cyl(x, y, z, r, h, turn=0):
    return Pos(x, y, z) * Rot(0, 0, turn) * Cylinder(r, h, align=LOW)


def build(p):
    # Shell outside: dia 200, 120 across the flats, R18 corners, R10 top edge
    body = extrude(outline(200, 60, 18), 30)
    body = fillet(body.faces().sort_by(Axis.Z)[-1].edges(), 10)

    # Raised pad: dia 82 and dia 60, R10 necks, R3 at the root
    pad2d = Circle(41) + Pos(*SMALL) * Circle(30)
    necks = [v for v in pad2d.vertices()
             if abs(math.hypot(v.X, v.Y) - 41) < 0.01
             and abs(math.hypot(v.X - SMALL[0], v.Y - SMALL[1]) - 30) < 0.01]
    pad2d = fillet(necks, 10)
    pad = Pos(0, 0, 25) * extrude(pad2d, 20)
    joined = body + pad
    root = new_edges(body, pad, combined=joined)
    body = fillet(root, 3)

    # Corner bosses: R14, 35 high, R2 on top, R2.5 where they meet the shell
    for x, y in BOSSES:
        b = cyl(x, y, 0, 14, 35, 90 if y > 0 else -90)
        b = fillet(b.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1], 2)
        joined = body + b
        seam = [e for e in new_edges(body, b, combined=joined) if e.center().Z > 0.1]
        body = fillet(seam, 2.5)

    # Cavity: dia 188, 108 across, R12 corners, 24 deep, R4 all around the roof
    cav = extrude(outline(188, 54, 12), 24)
    for x, y in BOSSES:
        cav -= cyl(x, y, -1, 14, 40, 90 if y > 0 else -90)
    cav -= cyl(0, 0, 19, 25, 10)
    cav -= cyl(SMALL[0], SMALL[1], 19, 19, 10)
    roof = [e for e in cav.edges()
            if abs(e.bounding_box().min.Z - 24) < 0.01]
    cav = fillet(roof, 4)
    body -= cav

    # Bores
    body -= cyl(0, 0, -1, p["bore"] / 2, 50)
    body -= cyl(SMALL[0], SMALL[1], -1, p["small_bore"] / 2, 50)
    body -= cyl(SMALL[0], SMALL[1], 40, p["cbore"] / 2, 10)

    # Corner holes with 1.5 x 45 chamfer at both ends
    r = p["bolt"] / 2
    for x, y in BOSSES:
        body -= cyl(x, y, -1, r, 40)
        body -= Pos(x, y, 0) * Cone(r + 1.5, r, 1.5, align=LOW)
        body -= Pos(x, y, 33.5) * Cone(r, r + 1.5, 1.5, align=LOW)

    # Six M12 tapping holes on dia 61, 15 deep, countersunk dia 12 x 90
    t = p["tap"] / 2
    d = 6 - t
    for i in range(6):
        a = math.radians(30 + 60 * i)
        x, y = 30.5 * math.cos(a), 30.5 * math.sin(a)
        body -= cyl(x, y, 30, t, 20)
        body -= Pos(x, y, 45 - d) * Cone(t, 6, d, align=LOW)
    return body
