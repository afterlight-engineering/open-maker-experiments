from build123d import *
import math

PARAMS = {
    "scale": {"value": 100, "min": 20, "max": 100, "step": 1, "label": "Scale in %"},
    "slide": {"value": 0, "min": -20, "max": 20, "step": 1, "label": "Tension block position"},
}

# X across (side plate at 0, left side plate at 264), Y towards the lower plate, Z up
W = 264.0      # over both side plates
T = 12.0       # side plates, box stop plates, web
DEPTH = 456.0
Z0 = 60.0      # lower edge of the side plates
ZT = 860.0     # upper edge
SY = 160.0     # shaft and belt axis
TAP = 4.2
CLR = 5.5
HEAD = 10.0


def cyl(o, d, dia, length):
    return Solid.make_cylinder(dia / 2, length, Plane(origin=o, z_dir=d))


def block(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def upright_slot(x0, x1, y, z, wide, long):
    h = (long - wide) / 2
    return [block(x0, x1, y - wide / 2, y + wide / 2, z - h, z + h),
            cyl((x0, y, z - h), (1, 0, 0), wide, x1 - x0),
            cyl((x0, y, z + h), (1, 0, 0), wide, x1 - x0)]


def side_plate(left):
    # xi = inner face, xo = outer face, n = outwards
    xi, xo, n, x0 = (W - T, W, 1, W - T) if left else (T, 0.0, -1, 0.0)
    pts = [(0, Z0), (DEPTH, Z0), (DEPTH, Z0 + 200), (200, Z0 + 200),
           (200, ZT), (120, ZT), (0, 560)]
    s = extrude(Plane.YZ.offset(x0) * make_face(Polyline(*pts, close=True)), T)
    c = []

    def through(y, z, dia):
        c.append(cyl((x0 - 1, y, z), (1, 0, 0), dia, T + 2))

    # bearing seat from the inside
    through(SY, 100, 20)
    c.append(cyl((xi - n, SY, 100), (n, 0, 0), 30, 10))
    # belt slot, guide groove outside, two screws for the block
    c.extend(upright_slot(x0 - 1, x0 + T + 1, SY, 790, 12, 64))
    c.append(block(min(xo - 3 * n, xo + n), max(xo - 3 * n, xo + n), SY - 10, SY + 10, 720, ZT + 1))
    for y in (SY - 20, SY + 20):
        through(y, 790, TAP)
    # receiving baffle, heads sunk outside
    for y in (24, 74, 124):
        through(y, 220, CLR)
        c.append(cyl((xo + n, y, 220), (-n, 0, 0), HEAD, 7))
    for z in (166, 436, 706):
        through(156, z, 4)
    if left:
        for y in (143, 209):
            for z in (67, 133):
                through(y, z, CLR)
        for y in (142, 192):
            through(y, 330, 5)
        for z in (320, 470, 620):
            through(169, z, 2)
        for z in (830, 850):
            through(187, z, 3.5)
    # threads in the edges
    xm = x0 + T / 2
    for z in (255, 370, 485):
        c.append(cyl((xm, -1, z), (0, 1, 0), TAP, 21))
    for z in (80, 160, 240):
        c.append(cyl((xm, DEPTH + 1, z), (0, -1, 0), TAP, 21))
    for y in (10, 40):
        c.append(cyl((xm, y, Z0 - 1), (0, 0, 1), TAP, 21))
    for y in (150, 190):
        c.append(cyl((xm, y, ZT + 1), (0, 0, -1), TAP, 21))
    return s - c


def stop_plate():
    a, b = -23.0, W + 23.0
    pts = [(a, 200), (b, 200), (b, 137), (b - 22, 120), (b - 55, 120), (b - 55, 160),
           (a + 55, 160), (a + 55, 120), (a + 22, 120), (a, 137)]
    s = extrude(Plane.XY.offset(ZT) * make_face(Polyline(*pts, close=True)), 10)
    c = []
    for x, e in ((-15.0, a - 1), (W + 15, b + 1)):
        c.append(cyl((x, SY, ZT - 1), (0, 0, 1), 8.5, 12))
        c.append(block(min(x, e), max(x, e), SY - 4.25, SY + 4.25, ZT - 1, ZT + 11))
    for x in (6.0, W - 6):
        for y in (150, 190):
            c.append(cyl((x, y, ZT - 1), (0, 0, 1), CLR, 12))
            c.append(cyl((x, y, ZT + 4), (0, 0, 1), HEAD, 7))
    return s - c


def reinforcement():
    s = block(0, W, 0, 50, Z0 - 10, Z0)
    c = []
    for x in (6.0, W - 6):
        for y in (10, 40):
            c.append(cyl((x, y, Z0 - 11), (0, 0, 1), CLR, 12))
            c.append(cyl((x, y, Z0 - 11), (0, 0, 1), HEAD, 7))
    return s - c


def box_stop(x0):
    s = block(x0, x0 + T, -194, 0, 215, 525)
    c = [cyl((x0 - 1, y, 220), (1, 0, 0), CLR, T + 2) for y in (-176, -126, -76, -26)]
    for z in (255, 370, 485):
        c.append(cyl((x0 + T / 2, -195, z), (0, 1, 0), TAP, 21))
        c.append(cyl((x0 + T / 2, 1, z), (0, -1, 0), TAP, 21))
    return s - c


def baffle(left):
    if left:
        s = block(W - T - 35, W - T, -194, 136, 215, 225)
        o, n = W - T + 1, -1
    else:
        s = block(T, T + 35, -194, 136, 215, 225)
        o, n = T - 1, 1
    return s - [cyl((o, -176 + 50 * i, 220), (n, 0, 0), TAP, 21) for i in range(7)]


def lower_plate():
    y0, y1 = DEPTH, DEPTH + 80
    s = block(0, W, y0, y0 + T, 0, 560)
    s = s + block(0, W, y0, y1, 0, 20)
    s = s + block(0, W, y0, y1, 540, 560)
    c = []
    for x in (55.0, 209.0):
        for z0, z1 in ((-1, 20), (540, 561)):
            c.append(block(x - 15, x + 15, y0 - 1, y0 + 40, z0, z1))
        for z in (10, 550):
            c.append(cyl((x, y0 + 39, z), (0, 1, 0), 5, 42))
    for x in (6.0, W - 6):
        for z in (80, 160, 240):
            c.append(cyl((x, y0 - 1, z), (0, 1, 0), CLR, T + 2))
            c.append(cyl((x, y0 + 6, z), (0, 1, 0), HEAD, 7))
    return s - c


def tension_block():
    # own frame: guide pads towards +x, body face at x = 9
    pts = [(-4, -14), (-8, -14), (-12, -10), (-12, 10), (-8, 14), (-4, 14),
           (-4, 25), (9, 25), (9, -25), (-4, -25)]
    s = extrude(Plane.XY.offset(-40) * make_face(Polyline(*pts, close=True)), 80)
    s = s + block(9, 12, -10, 10, 25, 40)
    s = s + block(9, 12, -10, 10, -40, -25)
    c = [cyl((0, 0, 0), (1, 0, 0), 30, 10), cyl((-4.5, 0, 0), (1, 0, 0), 25, 6)]
    for y in (-20, 20):
        c.extend(upright_slot(-5, 10, y, 0, 6.5, 60))
    c.append(cyl((-6, 0, 41), (0, 0, -1), 6.8, 38))
    c.append(cyl((-6, 0, -41), (0, 0, 1), 6.8, 38))
    return s - c


def bearing():
    outer = Cylinder(15, 9)
    outer = fillet(outer.edges(), 0.6) - Cylinder(11.7, 12)
    inner = Cylinder(8.5, 9) - Cylinder(5, 12)
    s = outer + inner
    for i in range(8):
        a = math.radians(45 * i)
        s = s + Pos(10.1 * math.cos(a), 10.1 * math.sin(a), 0) * Sphere(2.38)
    return Pos(W - T + 4.5, SY, 100) * Rot(0, 90, 0) * s


def shaft():
    s = Part() + cyl((T, SY, 100), (1, 0, 0), 12, W - 2 * T)
    s = s + cyl((T - 10, SY, 100), (1, 0, 0), 10, 11)
    return s + cyl((W - T - 1, SY, 100), (1, 0, 0), 10, 46)


def build(p):
    k = p["scale"] / 100.0
    zb = 790 + p["slide"]
    tb = tension_block()
    parts = {
        "Side plate": (side_plate(False), "right"),
        "Material stop plate": (stop_plate(), "bottom"),
        "Left side plate": (side_plate(True), "left"),
        "Bearing 6200": (bearing(), "left"),
        "Receiving shaft": (shaft(), "left"),
        "Box stop plate 1": (box_stop(0.0), "left"),
        "Box stop plate 2": (box_stop(W - T), "left"),
        "Lower plate": (lower_plate(), "front"),
        "Belt tension block 1": (Pos(-9, SY, zb) * tb, "left"),
        "Belt tension block 2": (Pos(W + 9, SY, zb) * Rot(0, 0, 180) * tb, "right"),
        "Receiving baffles": (Compound([baffle(False).solids()[0], baffle(True).solids()[0]]), "bottom"),
        "L reinforcement": (reinforcement(), "top"),
    }
    out = {}
    for name, (s, side) in parts.items():
        out[name] = {"shape": s if k == 1 else s.scale(k), "lies_on": side}
    return out
