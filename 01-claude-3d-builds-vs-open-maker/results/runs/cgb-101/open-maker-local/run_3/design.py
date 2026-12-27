from build123d import *
import math

PARAMS = {
    "height": {"value": 45, "min": 42, "max": 60, "step": 1, "label": "Total height"},
    "big_bore": {"value": 40, "min": 30, "max": 44, "step": 0.1, "label": "Large bore"},
    "small_bore": {"value": 28, "min": 16, "max": 32, "step": 0.1, "label": "Small bore"},
    "cbore": {"value": 35, "min": 33, "max": 42, "step": 0.1, "label": "Counterbore"},
    "bolt": {"value": 12, "min": 8, "max": 14, "step": 0.1, "label": "Corner holes"},
    "tap": {"value": 10.2, "min": 8, "max": 11.8, "step": 0.1, "label": "M12 core holes"},
}

LOW = (Align.CENTER, Align.CENTER, Align.MIN)
BIG = (40, 0)
SMALL = (-20, 15)
BOLTS = [(x, y) for x in (-57, 57) for y in (-60, 60)]


def cyl(c, r, z0, z1):
    # the seam looks away from the body
    turn = 90 if c[1] > 0 else -90
    return Pos(c[0], c[1], z0) * Rot(0, 0, turn) * Cylinder(r, z1 - z0, align=LOW)


def cone(c, r0, r1, z0, z1):
    return Pos(c[0], c[1], z0) * Cone(r0, r1, z1 - z0, align=LOW)


def outline(r, half, corner):
    s = Circle(r) & Rectangle(3 * r, 2 * half)
    return fillet(s.vertices(), corner)


def on_boss(e, c):
    pts = [e @ t for t in (0, 0.5, 1)]
    near = all(abs(math.hypot(q.X - c[0], q.Y - c[1]) - 14) < 0.02 for q in pts)
    return near and pts[1].Z > 0.01 and pts[1].Z < 30.01 and abs(pts[1].Y) < 62


def build(p):
    h = p["height"]

    # shell, outside
    body = extrude(outline(100, 60, 18), 30)
    body = fillet(body.edges().group_by(Axis.Z)[-1], 10)

    # corner bosses, R2.5 where they meet the shell, R2 on top
    for c in BOLTS:
        body = body + cyl(c, 14, 0, 35)
    body = fillet([e for e in body.edges() if any(on_boss(e, c) for c in BOLTS)], 2.5)
    body = fillet(body.edges().filter_by(
        lambda e: abs((e @ 0).Z - 35) < 0.001 and abs((e @ 0.5).Z - 35) < 0.001), 2)

    # raised pad, R10 in the neck, R3 at its foot
    pad = Pos(*BIG) * Circle(41) + Pos(*SMALL) * Circle(30)
    ax, ay = SMALL[0] - BIG[0], SMALL[1] - BIG[1]
    d = math.hypot(ax, ay)
    a = (d * d + 41 ** 2 - 30 ** 2) / (2 * d)
    k = math.sqrt(41 ** 2 - a * a)
    necks = [(BIG[0] + a * ax / d - s * k * ay / d, BIG[1] + a * ay / d + s * k * ax / d) for s in (1, -1)]
    vs = [v for v in pad.vertices() if any(math.hypot(v.X - n[0], v.Y - n[1]) < 0.01 for n in necks)]
    pad = fillet(vs, 10)
    body = body + Pos(0, 0, 29) * extrude(pad, h - 29)

    def pad_foot(e):
        q = [e @ t for t in (0, 0.5, 1)]
        if not all(abs(v.Z - 30) < 0.001 for v in q):
            return False
        m = q[1]
        return (math.hypot(m.X - BIG[0], m.Y - BIG[1]) < 45
                or math.hypot(m.X - SMALL[0], m.Y - SMALL[1]) < 34)
    body = fillet(body.edges().filter_by(pad_foot), 3)

    # hollow, with the bosses left standing and R4 under the roof
    cav = extrude(outline(94, 54, 12), 24)
    for c in BOLTS:
        cav = cav - cyl(c, 14, -1, 25)
    cav = cav - cyl(BIG, 25, 19, 25) - cyl(SMALL, 19, 19, 25)
    cav = fillet(cav.edges().filter_by(
        lambda e: all(abs((e @ t).Z - 24) < 0.001 for t in (0, 0.5, 1))), 4)
    body = body - cav

    # bores
    body = body - cyl(BIG, p["big_bore"] / 2, -1, h + 1)
    body = body - cyl(SMALL, p["small_bore"] / 2, -1, h + 1)
    body = body - cyl(SMALL, p["cbore"] / 2, h - 5, h + 1)

    # corner holes, 1.5 x 45 at both ends
    r = p["bolt"] / 2
    for c in BOLTS:
        body = body - cyl(c, r, -1, 36)
        body = body - cone(c, r + 1.5, r, 0, 1.5) - cone(c, r, r + 1.5, 33.5, 35)

    # six M12 core holes on 61, 15 deep, countersunk to 12 x 90 degrees
    t = p["tap"] / 2
    for i in range(6):
        w = math.radians(30 + 60 * i)
        c = (BIG[0] + 30.5 * math.cos(w), BIG[1] + 30.5 * math.sin(w))
        body = body - cyl(c, t, h - 15, h + 1) - cone(c, t, 6, h - (6 - t), h)
    return body
