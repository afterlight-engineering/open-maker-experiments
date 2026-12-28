from build123d import *
import math

# Lies on its back face. Front view of the drawing = seen from the top (+Z).
# Origin in X and Y = centre of the main bore.
PARAMS = {
    "scale": {"value": 100, "min": 20, "max": 100, "step": 1, "label": "Scale %"},
    "thick": {"value": 50, "min": 48, "max": 60, "step": 0.5, "label": "Thickness"},
    "seat": {"value": 125, "min": 120, "max": 132, "step": 0.1, "label": "Bearing seat, front"},
    "seat_depth": {"value": 33.2, "min": 10, "max": 40, "step": 0.1, "label": "Seat depth"},
    "bore": {"value": 115, "min": 90, "max": 118, "step": 0.5, "label": "Bore, back"},
    "pocket": {"value": 12, "min": 4, "max": 18, "step": 0.5, "label": "Pocket depth"},
}

TOP = 413.0
BOTTOM = TOP - 540.0
RIGHT = 86.0
LEFT = RIGHT - 272.0
UP = (Align.CENTER, Align.CENTER, Align.MIN)


def outline():
    s = 5 * math.sqrt(0.5)
    t30 = math.tan(math.radians(30))
    c30 = math.cos(math.radians(30))
    ledge = TOP - 304
    # R5 relief under the column, 5 mm deep, running into the 60 degree slope
    rx, ry = -RIGHT, ledge - 5
    sx, sy = rx + 2.5, ry - 5 * c30
    # R50 tangent to the slope and to the left edge
    cx = LEFT + 50
    tx = cx - 25
    ty = sy - (sx - tx) * t30
    cy = ty - 50 * c30
    nx = LEFT + 255
    ny = BOTTOM + 67
    edges = [
        Line((LEFT, BOTTOM), (nx, BOTTOM)),
        Line((nx, BOTTOM), (nx, ny - 5)),
        ThreePointArc((nx, ny - 5), (nx + 5 - s, ny - 5 + s), (nx + 5, ny)),
        Line((nx + 5, ny), (RIGHT - 5, ny)),
        ThreePointArc((RIGHT - 5, ny), (RIGHT - 5 + s, ny + 5 - s), (RIGHT, ny + 5)),
        Line((RIGHT, ny + 5), (RIGHT, TOP)),
        Line((RIGHT, TOP), (-RIGHT, TOP)),
        Line((-RIGHT, TOP), (-RIGHT, ledge)),
        ThreePointArc((-RIGHT, ledge), (rx + 5, ry), (sx, sy)),
        Line((sx, sy), (tx, ty)),
        ThreePointArc((tx, ty), (cx - 50 * c30, cy + 25), (LEFT, cy)),
        Line((LEFT, cy), (LEFT, BOTTOM)),
    ]
    return make_face(edges)


def pocket_face():
    a, b = 39.0, 54.0
    top = TOP - 35
    sh = TOP - 135
    ox = b - 58
    oy = sh - math.sqrt(58 ** 2 - (a - ox) ** 2)
    low = math.sqrt(100 ** 2 - b ** 2)
    m = math.atan2(sh - oy, a - ox) / 2
    mx, my = ox + 58 * math.cos(m), oy + 58 * math.sin(m)
    edges = [
        Line((-a, top), (a, top)),
        Line((a, top), (a, sh)),
        ThreePointArc((a, sh), (mx, my), (b, oy)),
        Line((b, oy), (b, low)),
        ThreePointArc((b, low), (0, 100), (-b, low)),
        Line((-b, low), (-b, oy)),
        ThreePointArc((-b, oy), (-mx, my), (-a, sh)),
        Line((-a, sh), (-a, top)),
    ]
    f = make_face(edges)
    corners = [v for v in f.vertices() if v.Y > top - 1 or v.Y < low + 1]
    return fillet(corners, 5)


def build(p):
    T = p["thick"]
    body = extrude(outline(), T)

    pk = extrude(pocket_face(), p["pocket"] + 1)
    cuts = [Pos(0, 0, -1) * pk, Pos(0, 0, T - p["pocket"]) * pk]

    def through(x, y, d):
        cuts.append(Pos(x, y, -1) * Cylinder(d / 2, T + 2, align=UP))

    def bored(x, y, d, depth):
        cuts.append(Pos(x, y, T - depth) * Cylinder(d / 2, depth + 1, align=UP))

    def tapped(place, d, depth, sink):
        # tap drill hole with 90 degree countersink; local +Z points out
        k = (sink - d) / 2
        cuts.append(place * Pos(0, 0, -depth) * Cylinder(d / 2, depth + 1, align=UP))
        if k > 0:
            cuts.append(place * Pos(0, 0, -k) * Cone(d / 2, sink / 2 + 0.5, k + 0.5, align=UP))

    def front(x, y):
        return Pos(x, y, T)

    # main bore and bearing seat
    through(0, 0, p["bore"])
    bored(0, 0, p["seat"], p["seat_depth"])
    # 3 x M16 on 157
    for w in (60, 180, 300):
        r = math.radians(w)
        tapped(front(78.5 * math.cos(r), 78.5 * math.sin(r)), 14, 45, 17)

    # holes in the web
    through(0, TOP - 170, 35)
    through(0, TOP - 240, 25)

    # column
    for x in (-65, 65):
        for y in (TOP - 30, TOP - 100):
            through(x, y, 14)
            bored(x, y, 20, 13)
        through(x, TOP - 65, 8)
        for y in (TOP - 155, TOP - 185):
            tapped(front(x, y), 8.5, 32.5, 11)
    for x in (-70, 70):
        tapped(front(x, TOP - 294), 8.5, 25, 8.5)

    # side bore with 3 x M6 on 65 from the back
    through(-145, 0, 54)
    for w in (90, 210, 330):
        r = math.radians(w)
        back = Pos(-145 + 32.5 * math.cos(r), 32.5 * math.sin(r), 0) * Rot(180, 0, 0)
        tapped(back, 5, 17, 6.05)

    # 2 x M6 beside the slope
    tapped(front(LEFT + 78, BOTTOM + 186), 5, 20, 7)
    tapped(front(LEFT + 78 + 7.7, BOTTOM + 200), 5, 20, 7)

    # 4 x M6 low on the left
    for x in (LEFT + 10, LEFT + 40):
        for y in (BOTTOM + 10, BOTTOM + 55):
            tapped(front(x, y), 5, 17, 6.05)

    # 2 x 11 with counterbore 18
    for x in (LEFT + 55, LEFT + 200):
        through(x, BOTTOM + 15, 11)
        bored(x, BOTTOM + 15, 18, 10)

    # 2 x M10 in the bottom edge
    for x in (LEFT + 20, LEFT + 235):
        tapped(Pos(x, BOTTOM, T / 2) * Rot(90, 0, 0), 8.5, 32.5, 11)

    part = body
    for c in cuts:
        part = part - c
    f = p["scale"] / 100
    if f != 1:
        part = scale(part, by=f)
    return part
