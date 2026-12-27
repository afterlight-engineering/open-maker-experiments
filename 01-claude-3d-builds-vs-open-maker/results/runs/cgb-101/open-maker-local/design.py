from build123d import *
import math

PARAMS = {
    "height": {"value": 45, "min": 45, "max": 60, "step": 1, "label": "Total height"},
    "big_bore": {"value": 40, "min": 30, "max": 44, "step": 0.1, "label": "Large bore"},
    "small_bore": {"value": 28, "min": 16, "max": 32, "step": 0.1, "label": "Small bore"},
    "seat": {"value": 35, "min": 33, "max": 42, "step": 0.1, "label": "Counterbore"},
    "bolt": {"value": 12, "min": 8, "max": 16, "step": 0.1, "label": "Bolt holes"},
    "tap": {"value": 10.2, "min": 9, "max": 11.8, "step": 0.1, "label": "M12 core holes"},
}

BODY_H = 30
BOSS_H = 35
CEILING = 24
HUB_Z = 19
BIG = (40, 0)        # the body is centred on the origin
SMALL = (-20, 15)
BOLTS = [(-57, -60), (57, -60), (57, 60), (-57, 60)]
BOSS_R = 14
LOW = (Align.CENTER, Align.CENTER, Align.MIN)


def cyl(at, r, z0, z1):
    return Pos(at[0], at[1], z0) * Cylinder(r, z1 - z0, align=LOW)


def outline(radius, half, corner):
    s = Circle(radius) & Rectangle(3 * radius, 2 * half)
    return fillet(s.vertices(), corner)


def foot(at, r, f):
    # the R4 round between a round boss and the ceiling
    with BuildPart() as ring:
        with BuildSketch(Plane.XZ):
            with Locations((r - 1, CEILING - f)):
                Rectangle(f + 1, f, align=(Align.MIN, Align.MIN))
            with Locations((r + f, CEILING - f)):
                Circle(f, mode=Mode.SUBTRACT)
        revolve(axis=Axis.Z)
    return Pos(at[0], at[1], 0) * ring.part


def chamfered_hole(at, r, z0, z1, c, both):
    tool = cyl(at, r, z0, z1)
    tool += Pos(at[0], at[1], z1 - c) * Cone(r, r + c, c, align=LOW)
    if both:
        tool += Pos(at[0], at[1], z0) * Cone(r + c, r, c, align=LOW)
    return tool


def build(p):
    top = p["height"]

    # outside
    cover = extrude(outline(100, 60, 18), BODY_H)
    cover = fillet(cover.edges().group_by(Axis.Z)[-1], 10)
    for at in BOLTS:
        cover = cover + cyl(at, BOSS_R, 0, BOSS_H)
    joint = []
    for e in cover.edges():
        b = e.bounding_box()
        if b.max.Z > BODY_H + 0.01 or b.max.Z < 0.01:
            continue
        ends = [e @ 0, e @ 0.5, e @ 1]
        for x, y in BOLTS:
            if all(abs(math.hypot(q.X - x, q.Y - y) - BOSS_R) < 0.01 for q in ends):
                joint.append(e)
    cover = fillet(joint, 2.5)
    cover = fillet(cover.edges().group_by(Axis.Z)[-1], 2)

    # raised pad
    pad = Pos(*BIG) * Circle(41) + Pos(*SMALL) * Circle(30)
    pad = fillet(pad.vertices(), 10)
    cover = cover + Pos(0, 0, BODY_H - 1) * extrude(pad, top - BODY_H + 1)
    base = []
    for e in cover.edges():
        b = e.bounding_box()
        if abs(b.min.Z - BODY_H) < 0.01 and abs(b.max.Z - BODY_H) < 0.01:
            q = e @ 0.5
            near = min(math.hypot(q.X - BIG[0], q.Y - BIG[1]) - 41,
                       math.hypot(q.X - SMALL[0], q.Y - SMALL[1]) - 30)
            away = min(math.hypot(q.X - x, q.Y - y) for x, y in BOLTS)
            if near < 6 and abs(q.Y) < 48 and away > 18:
                base.append(e)
    cover = fillet(base, 3)

    # inside, with the bosses left standing
    cavity = extrude(outline(94, 54, 12), CEILING)
    cavity = fillet(cavity.edges().group_by(Axis.Z)[-1], 4)
    for at in BOLTS:
        cavity = cavity - cyl(at, BOSS_R, -1, CEILING + 1) - foot(at, BOSS_R, 4)
    for at, r in ((BIG, 25), (SMALL, 19)):
        cavity = cavity - cyl(at, r, HUB_Z, CEILING + 1) - foot(at, r, 4)

    part = cover - cavity

    # holes
    part -= cyl(BIG, p["big_bore"] / 2, -1, top + 1)
    part -= cyl(SMALL, p["small_bore"] / 2, -1, top + 1)
    part -= cyl(SMALL, p["seat"] / 2, top - 5, top + 1)
    for at in BOLTS:
        part -= chamfered_hole(at, p["bolt"] / 2, 0, BOSS_H, 1.5, True)
    sink = (12 - p["tap"]) / 2
    for i in range(6):
        a = math.radians(30 + 60 * i)
        at = (BIG[0] + 30.5 * math.cos(a), BIG[1] + 30.5 * math.sin(a))
        part -= chamfered_hole(at, p["tap"] / 2, top - 15, top, sink, False)
    return part
