from build123d import *
import math

PARAMS = {
    "bore": {"value": 40, "min": 30, "max": 42, "step": 0.1, "label": "Large bore"},
    "small_bore": {"value": 28, "min": 16, "max": 30, "step": 0.1, "label": "Small bore"},
    "cbore": {"value": 35, "min": 32, "max": 40, "step": 0.1, "label": "Counterbore"},
    "bolt": {"value": 12, "min": 8, "max": 14, "step": 0.1, "label": "Bolt holes"},
    "tap": {"value": 10.2, "min": 8, "max": 11.6, "step": 0.1, "label": "M12 tap holes"},
}

UP = (Align.CENTER, Align.CENTER, Align.MIN)

# Origin: centre of the diameter 200 outline. Z = 0: open rim.
BIG = (40, 0)
SMALL = (-20, 15)
BOLTS = [(-57, -60), (57, -60), (-57, 60), (57, 60)]


def outline(radius, half, corner):
    s = Circle(radius) & Rectangle(4 * radius, 2 * half)
    return fillet(s.vertices(), corner)


def cyl(at, r, z0, z1):
    return Pos(at[0], at[1], z0) * Cylinder(r, z1 - z0, align=UP)


def cone(at, r0, r1, z0, z1):
    return Pos(at[0], at[1], z0) * Cone(r0, r1, z1 - z0, align=UP)


def on_circle(e, at, r):
    for t in (0, 0.3, 0.5, 1):
        q = e.position_at(t)
        if abs(math.hypot(q.X - at[0], q.Y - at[1]) - r) > 0.01:
            return False
    return True


def build(p):
    # Outer shell, R10 round the top
    body = extrude(outline(100, 60, 18), 30)
    body = fillet(body.edges().group_by(Axis.Z)[-1], 10)

    # Raised pad with R10 necks and R3 at its foot
    pad = Pos(*BIG) * Circle(41) + Pos(*SMALL) * Circle(30)
    pad = fillet(pad.vertices(), 10)
    body = body + extrude(Pos(0, 0, 29) * pad, 16)
    foot = []
    for e in body.edges():
        q = e.position_at(0.5)
        a, b = e.position_at(0), e.position_at(1)
        level = max(abs(q.Z - 30), abs(a.Z - 30), abs(b.Z - 30)) < 0.01
        if level and math.hypot(q.X, q.Y) < 85 and abs(q.Y) < 49:
            foot.append(e)
    body = fillet(foot, 3)

    # Four bolt bosses, R2.5 to the body and R2 on top
    for at in BOLTS:
        body = body + cyl(at, 14, 0, 35)
    for at in BOLTS:
        joint = []
        for e in body.edges():
            zs = [e.position_at(t).Z for t in (0, 0.5, 1)]
            if on_circle(e, at, 14) and max(zs) < 34.9 and max(zs) > 0.01:
                joint.append(e)
        body = fillet(joint, 2.5)
    rims = [e for e in body.edges() for at in BOLTS
            if on_circle(e, at, 14) and abs(e.position_at(0).Z - 35) < 0.01
            and abs(e.position_at(0.5).Z - 35) < 0.01]
    body = fillet(rims, 2)

    # Cavity: 24 deep, R4 at the ceiling and round every boss
    pocket = extrude(outline(94, 54, 12), 24)
    pocket = fillet(pocket.edges().group_by(Axis.Z)[-1], 4)
    keep = Pos(0, 0, 24) * Box(260, 200, 6, align=UP)
    posts = [(at, 14, 0) for at in BOLTS] + [(BIG, 25, 19), (SMALL, 19, 19)]
    for at, r, z0 in posts:
        keep = keep + cyl(at, r, z0, 26)
    roots = [e for e in keep.edges() for at, r, z0 in posts
             if on_circle(e, at, r) and abs(e.position_at(0).Z - 24) < 0.01
             and abs(e.position_at(0.5).Z - 24) < 0.01]
    keep = fillet(roots, 4)
    body = body - (pocket - keep)

    # Bores
    body = body - cyl(BIG, p["bore"] / 2, -1, 46)
    body = body - cyl(SMALL, p["small_bore"] / 2, -1, 46)
    body = body - cyl(SMALL, p["cbore"] / 2, 40, 46)

    # Bolt holes, 1.5 x 45 degrees at both ends
    r = p["bolt"] / 2
    for at in BOLTS:
        body = body - cyl(at, r, -1, 36)
        body = body - cone(at, r + 2.5, r, -1, 1.5)
        body = body - cone(at, r, r + 2.5, 33.5, 36)

    # Six M12 tap holes, 15 deep on diameter 61, countersunk to 12
    t = p["tap"] / 2
    for i in range(6):
        a = math.radians(30 + 60 * i)
        at = (BIG[0] + 30.5 * math.cos(a), BIG[1] + 30.5 * math.sin(a))
        body = body - cyl(at, t, 30, 46)
        body = body - cone(at, t, 7, 45 - (6 - t), 46)
    return body
