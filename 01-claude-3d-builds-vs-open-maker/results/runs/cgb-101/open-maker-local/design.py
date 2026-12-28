from build123d import *
import math

PARAMS = {
    "height": {"value": 45, "min": 42, "max": 60, "step": 0.5, "label": "Total height"},
    "bore_big": {"value": 40, "min": 30, "max": 45, "step": 0.1, "label": "Large bore"},
    "bore_small": {"value": 28, "min": 18, "max": 33, "step": 0.1, "label": "Small bore"},
    "bolt": {"value": 12, "min": 6, "max": 16, "step": 0.1, "label": "Corner bolt holes"},
    "tap": {"value": 10.2, "min": 8, "max": 11.8, "step": 0.1, "label": "M12 thread core holes"},
}

BIG = (40, 0)
SMALL = (-20, 15)
BOLTS = [(57, 60), (-57, 60), (57, -60), (-57, -60)]
BODY_H, BOSS_H, CEIL, INNER = 30, 35, 24, 19
BOSS_R = 14


def cyl(x, y, r, z0, z1):
    return Pos(x, y, z0) * Cylinder(
        r, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def cone(x, y, r0, r1, z0, z1):
    return Pos(x, y, z0) * Cone(
        r0, r1, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))


def outline(radius, half, corner):
    # Circle cut by two flats, with rounded corners
    with BuildSketch() as s:
        Circle(radius)
        Rectangle(3 * radius, 2 * half, mode=Mode.INTERSECT)
        fillet(s.vertices(), corner)
    return s.sketch


def boss(x, y):
    # Boss with its R2 rim, the seam of the cylinder turned outwards
    f = 2
    k = math.sqrt(0.5)
    with BuildPart() as c:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline((BOSS_R, BOSS_H - f), (BOSS_R, 0), (0, 0), (0, BOSS_H), (BOSS_R - f, BOSS_H))
                ThreePointArc((BOSS_R - f, BOSS_H),
                              (BOSS_R - f + f * k, BOSS_H - f + f * k),
                              (BOSS_R, BOSS_H - f))
            make_face()
        revolve(axis=Axis.Z)
    return Pos(x, y, 0) * Rot(0, 0, 90 if y > 0 else -90) * c.part


def flared(x, y, r, z0, f):
    # Column that runs into the ceiling with a fillet of radius f
    top = CEIL + 1
    k = math.sqrt(0.5)
    with BuildPart() as c:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline((r, CEIL - f), (r, z0), (0, z0), (0, top), (r + f, top), (r + f, CEIL))
                ThreePointArc((r + f, CEIL), (r + f - f * k, CEIL - f + f * k), (r, CEIL - f))
            make_face()
        revolve(axis=Axis.Z)
    return Pos(x, y, 0) * c.part


def pad_outline(grow):
    # Two lobes with R10 necks; grown outwards by "grow"
    with BuildSketch() as s:
        with Locations(BIG):
            Circle(41 + grow)
        with Locations(SMALL):
            Circle(30 + grow)
        neck = [v for v in s.vertices()
                if abs(math.hypot(v.X - BIG[0], v.Y - BIG[1]) - 41 - grow) < 0.01
                and abs(math.hypot(v.X - SMALL[0], v.Y - SMALL[1]) - 30 - grow) < 0.01]
        fillet(neck, 10 - grow)
    return s.sketch


def pad(h):
    # The pad on a thin plate, so that its R3 foot is made on a plain face
    z0 = BODY_H - 3
    with BuildPart() as b:
        with Locations((0, 0, z0)):
            Box(200, 120, 3, align=(Align.CENTER, Align.CENTER, Align.MIN))
        add(Pos(0, 0, BODY_H) * extrude(pad_outline(0), amount=h - BODY_H))
        foot = []
        for e in b.edges():
            m = e @ 0.5
            if (abs(m.Z - BODY_H) < 0.01 and abs((e @ 0).Z - BODY_H) < 0.01
                    and abs(m.X) < 95 and abs(m.Y) < 55):
                foot.append(e)
        fillet(foot, 3)
    trim = Pos(0, 0, z0 - 1) * extrude(pad_outline(3.5), amount=h)
    return b.part & trim


def build(p):
    h = p["height"]

    # Outer body with its four bosses
    with BuildPart() as b:
        add(outline(100, 60, 18))
        extrude(amount=BODY_H)
        fillet(b.faces().sort_by(Axis.Z)[-1].edges(), 10)
        for x, y in BOLTS:
            add(boss(x, y))
        joint = []
        for e in b.edges():
            m = e @ 0.5
            near = min(abs(math.hypot(m.X - x, m.Y - y) - BOSS_R) for x, y in BOLTS)
            if near < 0.01 and 0.01 < m.Z < BODY_H + 0.01 and abs(m.Y) < 60.05:
                joint.append(e)
        fillet(joint, 2.5)

    # Cavity, with the columns and inner collars left standing
    with BuildPart() as c:
        add(outline(94, 54, 12))
        extrude(amount=CEIL)
        fillet(c.faces().sort_by(Axis.Z)[-1].edges(), 4)
    cavity = c.part
    for x, y in BOLTS:
        cavity = cavity - flared(x, y, BOSS_R, -1, 4)
    cavity = cavity - flared(BIG[0], BIG[1], 25, INNER, 4)
    cavity = cavity - flared(SMALL[0], SMALL[1], 19, INNER, 4)

    part = (b.part + pad(h)) - cavity

    # Bores
    part = part - cyl(BIG[0], BIG[1], p["bore_big"] / 2, -1, h + 1)
    part = part - cyl(SMALL[0], SMALL[1], p["bore_small"] / 2, -1, h + 1)
    part = part - cyl(SMALL[0], SMALL[1], 17.5, h - 5, h + 1)

    # Corner bolt holes, chamfered 1.5 at both ends
    r = p["bolt"] / 2
    for x, y in BOLTS:
        part = part - cyl(x, y, r, -1, BOSS_H + 1)
        part = part - cone(x, y, r + 1.5, r, 0, 1.5)
        part = part - cone(x, y, r, r + 1.5, BOSS_H - 1.5, BOSS_H)

    # Six M12 core holes, 15 deep, countersunk to 12
    t = p["tap"] / 2
    for i in range(6):
        a = math.radians(30 + 60 * i)
        x = BIG[0] + 30.5 * math.cos(a)
        y = BIG[1] + 30.5 * math.sin(a)
        part = part - cyl(x, y, t, h - 15, h + 1)
        part = part - cone(x, y, t, 6, h - (6 - t), h)
    return part
