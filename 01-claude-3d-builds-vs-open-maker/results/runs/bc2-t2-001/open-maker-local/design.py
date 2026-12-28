from build123d import *
import math

PARAMS = {
    "stroke": {"value": 0, "min": 0, "max": 50, "step": 1, "label": "Stroke position"},
    "gap": {"value": 0, "min": 0, "max": 0.3, "step": 0.05, "label": "Extra gap in bores"},
}

# X = cylinder axis, Y = roller axis (+Y is the wall side), Z = up
LOW = (Align.CENTER, Align.CENTER, Align.MIN)
OX = Rot(0, 90, 0)
OY = Rot(-90, 0, 0)

BX = 60.6            # left end of base plate
SX, SZ = BX + 15, 15  # roller axis
MX = BX + 30         # left edge of main plate
EX = BX + 95         # right end of base plate
CY, CZ = 2, 101      # cylinder axis
GX, GZ = 101.6, 61.5  # carriage centre
SLOT = MX + 22.5


def bx(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def cx(r, x0, x1, y, z):
    return Pos(x0, y, z) * OX * Cylinder(r, x1 - x0, align=LOW)


def cy(r, x, y0, y1, z):
    return Pos(x, y0, z) * OY * Cylinder(r, y1 - y0, align=LOW)


def cz(r, x, y, z0, z1):
    return Pos(x, y, z0) * Cylinder(r, z1 - z0, align=LOW)


def rev(pts):
    return revolve(Plane.XZ * make_face(Polyline(*pts, close=True)), Axis.Z, 360)


def nut(af, h, r):
    c = af / math.sqrt(3)
    k = (c - af / 2) * 0.62
    body = extrude(RegularPolygon(c, 6), h)
    q = c + 0.6
    d = k + 0.6 * 0.62
    env = rev([(0, 0), (af / 2, 0), (q, d), (q, h - d), (af / 2, h), (0, h)])
    hole = rev([(0, -1), (r + 1.4, -1), (r + 0.4, 0), (r, 0.4), (r, h - 0.4), (r + 0.4, h), (r + 1.4, h + 1), (0, h + 1)])
    return (body & env) - hole


def cylinder_body():
    b = rev([(0, 0), (13, 0), (13.5, 0.5), (13.5, 16.5), (13, 17), (10.75, 17), (10.75, 109), (13, 109),
             (13.5, 109.5), (13.5, 125.5), (13, 126), (11, 126), (11, 137.3), (10.3, 138), (4, 138), (4, 98.5),
             (9.75, 98.5), (9.75, 25), (0, 25)])
    b = Pos(0, CY, CZ) * OX * b
    for x in (8, 117):
        b -= cz(8.57 / 2, x, CY, CZ + 7, CZ + 20)
    b -= bx(118, 126.5, CY + 12.5, CY + 20, CZ - 20, CZ + 20)
    b -= bx(118, 126.5, CY - 20, CY - 12.5, CZ - 20, CZ + 20)
    return b


def piston_rod():
    r = rev([(0, 0), (9.75, 0), (9.75, 22), (4, 22), (4, 138.2), (3.2, 139), (0, 139)])
    r = Pos(26.5, CY, CZ) * OX * r
    r -= bx(138, 146, CY + 3, CY + 6, CZ - 6, CZ + 6)
    r -= bx(138, 146, CY - 6, CY - 3, CZ - 6, CZ + 6)
    return r


def end_pulley(g):
    a = 4 + g
    s = rev([(a, 0), (7.5, 0), (8, 0.5), (8, 2), (6, 2), (6, 6.2), (8, 6.2), (8, 9.7), (7.5, 10.2), (a, 10.2)])
    s = Pos(153.5, CY, CZ) * OX * s
    s -= bx(159.7, 165, CY - 10, CY + 10, CZ + 7.25, CZ + 10)
    s -= bx(159.7, 165, CY - 10, CY + 10, CZ - 10, CZ - 7.25)
    return s


def switch():
    bore = 10.85

    def loop(r):
        w = extrude(Plane.YZ * Circle(r), 6.5)
        return w + Pos(0, 0, 1.85) * w + bx(0, 6.5, -r, r, 0, 1.85)
    band = Pos(7.25, 0, 0) * (loop(11.3) - loop(bore))
    case = bx(0, 21, -3.5, 3.5, 12.6, 19.35)
    case = fillet(case.edges().filter_by(Axis.X).sort_by(Axis.Z)[-2:], 1.2)
    foot = bx(4.5, 17.5, -3.5, 3.5, 10, 12.6) - cx(bore, 0, 30, 0, 0)
    s = band + case + foot
    s += cx(2.4, 21, 23.9, 0, 16.5) + cx(1.95, 23.9, 29, 0, 16.5)
    s += cz(1.85, 6.1, 0, 19, 19.7)
    return s


def speed_controller():
    s = rev([(0, 0), (8.57 / 2, 0), (8.57 / 2, 6.7), (5, 6.7), (5, 11.3), (0, 11.3)])
    s += Pos(0, 0, 11.3) * extrude(RegularPolygon(12.5 / math.sqrt(3), 6), 3.6)
    s += rev([(0, 14.9), (7.1, 14.9), (7.1, 32), (4.8, 32), (4.8, 35.3), (4, 36.1), (0, 36.1)])
    arm = rev([(0, 0), (4.35, 0), (4.35, 8.5), (5.65, 8.5), (5.65, 18.4), (4.75, 18.4), (4.75, 19.3),
               (5.65, 19.3), (5.65, 20.5), (2.5, 20.5), (2.5, 9), (0, 9)])
    return s + Pos(0, 0, 21.7) * Rot(90, 0, 0) * arm


def base_plate(g):
    b = bx(BX, EX, 0, 12, 39, 84) + bx(BX, MX, 0, 12, 0, 40)
    outer = [e for e in b.edges().filter_by(Axis.Y)
             if not (abs(e.center().X - MX) < 0.1 and abs(e.center().Z - 39) < 0.1)]
    b = chamfer(outer, 1)
    b -= bx(BX - 1, EX + 1, 10, 13, GZ - 20, GZ + 20)
    b -= cy(10 + g, SX, -1, 8, SZ)
    b -= cy(4.25, SX, 7, 13, SZ)
    for x in (GX - 14, GX + 14):
        for z in (GZ - 14, GZ + 14):
            b -= cy(1.7, x, -1, 13, z)
            b -= cy(3, x, -1, 3.5, z)
    for d in (-22, 0, 22):
        b -= cz(2.1, MX + 32.5 + d, 6, 38, 51)
    for z in (45, 78):
        b -= cx(2.1, EX - 12, EX + 1, 6, z)
    return b


def drive_bar():
    x0, x1 = EX, EX + 8
    b = bx(x0, x1, 0, 12, 39, 111) + bx(x0, x1, -8, 12, 83.6, 111)
    b += bx(x0, x1, -5, 0.5, 78.6, 84) - cx(5, x0 - 1, x1 + 1, -5, 78.6)
    b -= bx(x0 - 1, x1 + 1, CY - 6.25, CY + 6.25, CZ, 112)
    b -= cx(6.25, x0 - 1, x1 + 1, CY, CZ)
    b -= bx(x0 + 4, x1 + 1, CY - 8.2, CY + 8.2, CZ, 112)
    b -= cx(8.2, x0 + 4, x1 + 1, CY, CZ)
    for z in (45, 78):
        b -= cx(2.75, x0 - 1, x1 + 1, 6, z)
        b -= Pos(x1 - 2.7, 6, z) * OX * Cone(2.75, 5.45, 2.7, align=LOW)
    return b


def bracket(g):
    b = bx(126, 131, CY - 16, CY + 22, CZ - 14, CZ + 14)
    front = b.edges().filter_by(Axis.X).group_by(Axis.Y)[0]
    b = chamfer(front, 5)
    b += bx(119, 131, CY + 14, CY + 22, CZ - 14, CZ + 14)
    b -= cx(11 + g, 125, 132, CY, CZ)
    for z in (CZ - 10, CZ + 10):
        b -= cy(2.1, 122.5, CY + 13, CY + 23, z)
    return b


def guide_bar(y0, side):
    # side = +1: the hook strip lies on the +Y side
    b = bx(MX - 5, MX + 80, y0, y0 + 15, 36, 44)
    b = fillet(b.edges().filter_by(Axis.Z), 2)
    b -= bx(MX, SLOT - 2.5, y0 - 1, y0 + 16, 35, 39)
    b -= bx(SLOT + 2.5, MX + 81, y0 - 1, y0 + 16, 35, 39)
    if side > 0:
        b -= bx(MX - 6, MX + 81, y0 - 1, y0 + 6, 35, 39.5)
        h = y0 + 10.5
    else:
        b -= bx(MX - 6, MX + 81, y0 + 9, y0 + 16, 35, 39.5)
        h = y0 + 4.5
    return b - cz(1.7, SLOT, h, 35, 45)


def retaining_block(y):
    b = bx(SLOT - 3.5, SLOT + 3.5, y - 4, y + 4, 30, 34)
    b = chamfer(b.edges().filter_by(Axis.Z), 0.5)
    return b - cz(1.25, SLOT, y, 29, 35)


def main_plate():
    x1 = MX + 102
    f = make_face(Polyline((MX + 1.5, 29), (MX + 80, 29), (x1, 38.6), (x1, 39), (MX + 1.5, 39),
                           (MX, 37.5), (MX, 30.5), close=True))
    b = Pos(0, 12, 0) * extrude(Plane.XZ * f, 132)
    cut = bx(EX, x1 + 5, 0, 20, 20, 45)
    corner = cut.edges().filter_by(Axis.Z).sort_by(lambda e: e.center().X + e.center().Y)[0]
    b -= fillet(corner, 3)
    b -= bx(SLOT - 2.5, SLOT + 2.5, -116, -4, 28, 40)
    b -= bx(SLOT - 3.5, SLOT + 3.5, -116, -4, 28, 34)
    for x in (SLOT - 3.5, SLOT + 3.5):
        for y in (-116, -4):
            b -= cz(1, x, y, 28, 34)
    for d in (-22, 0, 22):
        b -= cz(2.75, MX + 32.5 + d, 6, 28, 40)
        b -= cz(5, MX + 32.5 + d, 6, 28, 34.5)
    return b


def shaft():
    s = cy(10, SX, -110, 8, SZ)
    s = chamfer(s.edges().filter_by(GeomType.CIRCLE), 0.5)
    s += cy(11.5, SX, -5, 0, SZ) & bx(SX - 20, SX + 20, -6, 1, SZ - 10.5, SZ + 10.5)
    s -= cy(2.5, SX, -111, -88, SZ)
    s -= cy(3.4, SX, -17.5, 9, SZ)
    return s


def bearing(y0, g):
    a = 10 + g
    b = rev([(a, 0.2), (a + 0.2, 0), (11, 0), (11, 0.2), (12.6, 0.2), (12.6, 0), (13.3, 0), (13.5, 0.2),
             (13.5, 3.8), (13.3, 4), (12.6, 4), (12.6, 3.8), (11, 3.8), (11, 4), (a + 0.2, 4), (a, 3.8)])
    return Pos(SX, y0, SZ) * OY * b


def sleeve(g):
    a = 13.5 + g
    s = rev([(a, 0), (15.2, 0), (15.5, 0.3), (15.5, 114.7), (15.2, 115), (a, 115), (a, 111), (12.5, 111),
             (12.5, 4), (a, 4)])
    return Pos(SX, -120, SZ) * OY * s


def clamp_ring(y0, g):
    a = 15.5 + g
    r = rev([(a, 0), (21, 0), (21.5, 0.5), (21.5, 9.5), (21, 10), (a, 10)])
    r -= bx(10, 25, -1, 1, -1, 11)
    r -= cy(1.7, 18, 0, 25, 5)
    r -= cy(3, 18, 6, 25, 5)
    r -= cy(1.25, 18, -25, 0, 5)
    return Pos(SX, y0, SZ) * OY * Rot(0, 0, -123) * r


def washer():
    w = rev([(3.3, 0), (10.8, 0), (11, 0.2), (11, 1.3), (10.8, 1.5), (3.3, 1.5)])
    return Pos(SX, -121.5, SZ) * OY * w


def carriage():
    x0, x1 = GX - 30.2, GX + 30.2
    b = bx(GX - 22.75, GX + 22.75, 10, 20.6, GZ - 20, GZ + 20)
    b += bx(x0, x1, 10.3, 20.6, GZ - 19.6, GZ + 19.6)
    b -= bx(x0 - 1, x1 + 1, 15.2, 21, GZ - 12.3, GZ + 12.3)
    for z in (GZ - 12.3, GZ + 12.3):
        b += cx(1, x0, x1, 18.5, z)
    for x in (GX - 14, GX + 14):
        for z in (GZ - 14, GZ + 14):
            b -= cy(1.25, x, 9, 14, z)
    b -= cx(0.75, x0 - 1, x0 + 5, 12.7, GZ)
    b -= cx(0.75, x1 - 5, x1 + 1, 12.7, GZ)
    return b


def rail():
    x0 = 68.4
    b = bx(x0, x0 + 150, 15.5, 24, GZ - 12, GZ + 12)
    b = chamfer(b.edges().filter_by(Axis.X), 0.4)
    for z in (GZ - 12.3, GZ + 12.3):
        b -= cx(1.25, x0 - 1, x0 + 151, 18.5, z)
    for i in range(4):
        b -= cy(2.25, x0 + 15 + 40 * i, 15, 25, GZ)
        b -= cy(4, x0 + 15 + 40 * i, 15, 20, GZ)
    return b


def build(p):
    g = p["gap"]
    up = Pos(0, 0, 6.5)
    mv = Pos(p["stroke"], 0, 6.5)

    def group(fixed, moving):
        out = []
        for s in fixed:
            out += list((up * s).solids())
        for s in moving:
            out += list((mv * s).solids())
        return out[0] if len(out) == 1 else Compound(children=out)

    big_nut = Pos(131, CY, CZ) * OX * Rot(0, 0, 90) * nut(29, 7, 11 + g)
    rod_nut = Pos(147.5, CY, CZ) * OX * nut(12, 6, 4 + g)
    rear_switch = Pos(17.5, CY, CZ) * Rot(50, 0, 0) * switch()
    front_switch = Pos(108.5, CY, CZ) * Rot(-40, 0, 0) * Rot(0, 0, 180) * switch()
    sc = speed_controller()

    return {
        "Cylinder Body": {"shape": group([cylinder_body()], []), "lies_on": "left"},
        "Piston Rod": {"shape": group([], [piston_rod()]), "lies_on": "left"},
        "Nuts and Pulley": {"shape": group([big_nut], [rod_nut, end_pulley(g)]), "lies_on": "left"},
        "Magnetic Switches": {"shape": group([rear_switch, front_switch], []), "lies_on": "left"},
        "Speed Controllers": {"shape": group([Pos(8, CY, 110.8) * sc, Pos(117, CY, 110.8) * sc], []), "lies_on": "top"},
        "Base Plate": {"shape": group([], [base_plate(g)]), "lies_on": "front"},
        "Bar and Bracket": {"shape": group([bracket(g)], [drive_bar()]), "lies_on": "right"},
        "Guide Bars": {"shape": group([], [guide_bar(-19, 1), guide_bar(-116, -1),
                                           retaining_block(-8.5), retaining_block(-111.5)]), "lies_on": "top"},
        "Main Plate": {"shape": group([], [main_plate()]), "lies_on": "top"},
        "Roller": {"shape": group([], [sleeve(g), clamp_ring(-16, g), clamp_ring(-117, g)]), "lies_on": "front"},
        "Shaft and Bearings": {"shape": group([], [shaft(), bearing(-9, g), bearing(-120, g), washer()]), "lies_on": "front"},
        "Linear Guide": {"shape": group([rail()], [carriage()]), "lies_on": "back"},
    }
