from build123d import *
import math

PARAMS = {
    "bore": {"value": 40, "min": 36, "max": 44, "step": 0.1, "label": "Large bore"},
    "small_bore": {"value": 13, "min": 10, "max": 15, "step": 0.1, "label": "Small bores"},
    "web": {"value": 10, "min": 6, "max": 14, "step": 0.5, "label": "Web thickness"},
    "floor_r": {"value": 2.5, "min": 0.5, "max": 2.8, "step": 0.1, "label": "Pocket floor fillet"},
    "oil": {"value": 5, "min": 2, "max": 7, "step": 0.5, "label": "Oil hole"},
}

# centres from the front view, large bore = origin
TOP = (123.2, 35.9)
LOW = (104.1, -18.5)
END = (161.3, 20.4)


def rad(a):
    return math.radians(a)


def on(c, r, q):
    """point at distance r from c towards q"""
    d = math.hypot(q[0] - c[0], q[1] - c[1])
    return (c[0] + (q[0] - c[0]) * r / d, c[1] + (q[1] - c[1]) * r / d)


def go(p, a, s):
    return (p[0] + s * math.cos(rad(a)), p[1] + s * math.sin(rad(a)))


def arc(c, p, q):
    """short arc round c from p to q"""
    r = math.hypot(p[0] - c[0], p[1] - c[1])
    m = on(c, r, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2))
    return Edge.make_three_point_arc((p[0], p[1], 0), (m[0], m[1], 0), (q[0], q[1], 0))


def seg(p, q):
    return Edge.make_line((p[0], p[1], 0), (q[0], q[1], 0))


def meet(c1, r1, c2, r2, side):
    """crossing of two circles, side +1 is left of c1->c2"""
    dx, dy = c2[0] - c1[0], c2[1] - c1[1]
    d = math.hypot(dx, dy)
    a = (d * d + r1 * r1 - r2 * r2) / (2 * d)
    h = math.sqrt(r1 * r1 - a * a) * side
    return (c1[0] + (a * dx - h * dy) / d, c1[1] + (a * dy + h * dx) / d)


def poly(pts):
    return Face(Wire.make_polygon([(x, y, 0) for x, y in pts], close=True))


def slab(face, width):
    return Part() + extrude(face, amount=width / 2, dir=(0, 0, 1), both=True)


def disc(c, r, width):
    return Pos(c[0], c[1], 0) * Cylinder(r, width)


def round_faces(part, half, r):
    e = part.edges().filter_by_position(Axis.Z, half - 0.01, half + 0.01)
    e += part.edges().filter_by_position(Axis.Z, -half - 0.01, -half + 0.01)
    return fillet(e, r)


def build(p):
    # lower pocket: centres of its R5 corners
    a = (57.7, -13.5)
    b = (a[0] + 32.2, a[1])
    c = go(a, 30, 28.7)
    d = go(c, -60, 15.5)
    # right pocket, 7 mm strut between the two
    e = go(c, 30, 17)
    f = go(e, -60, 14.8)

    def diag(x, off):
        return a[1] + (x - a[0]) * math.tan(rad(30)) + off / math.cos(rad(30))

    # arm outline
    top_d = 22.2
    edge_x = 108.2
    foot = (TOP[0] - 8.25 * math.sin(rad(10)), 0)
    y_top = lambda x: top_d / math.cos(rad(10)) + x * math.tan(rad(10))
    outline = [
        (0, y_top(0)), (foot[0], y_top(foot[0])), TOP,
        (125.7, diag(125.7, 5)), (edge_x, diag(edge_x, 5)),
        (edge_x, LOW[1]), (LOW[0], -25), (0, -25),
    ]
    arm = slab(poly(outline), 24)

    # upper pocket: R31 round the large bore, R65 into the 30 degree line
    o = (0, 0)
    along = math.sqrt(36 ** 2 - (top_d - 10) ** 2)
    tl = go(go(o, 10, along), 100, top_d - 10)
    s = (68.1, diag(68.1, 10))
    q = go(s, 120, 65)
    bl = meet(o, 36, q, 60, -1)
    t1 = go(tl, 100, 5)
    t2, t3 = on(o, 31, tl), on(o, 31, bl)
    t4 = on(q, 65, bl)
    xr = 114.6
    v1 = (xr, diag(xr, 10))
    v2 = (xr, t1[1] + (xr - t1[0]) * math.tan(rad(10)))
    face1 = Sketch() + Face(Wire([
        arc(tl, t1, t2), arc(o, t2, t3), arc(bl, t3, t4), arc(q, t4, s),
        seg(s, v1), seg(v1, v2), seg(v2, t1),
    ]))
    face1 = fillet(face1.vertices().filter_by_position(Axis.X, xr - 0.01, xr + 0.01), 3)
    face2 = offset(poly([a, b, d, c]), 5, kind=Kind.ARC)
    face3 = offset(poly([e, f, go(f, 30, 18.4), go(e, 30, 18.4)]), 5, kind=Kind.ARC)

    for face in (face1, face2, face3):
        cut = Part() + extrude(Pos(0, 0, p["web"] / 2) * face, amount=20, dir=(0, 0, 1))
        cut = fillet(cut.faces().sort_by(Axis.Z)[0].edges(), p["floor_r"])
        arm = arm - cut - mirror(cut, Plane.XY)
    arm = round_faces(arm, 12, 0.5)

    # the short strut is 20 wide, 2 mm below the arm on each side
    strut = poly([go(c, 120, 5), go(e, 120, 5), f, LOW, (b[0], LOW[1])])
    recess = Part() + extrude(Pos(0, 0, 10) * strut, amount=10, dir=(0, 0, 1))
    arm = arm - recess - mirror(recess, Plane.XY)

    # lower flange, 25 wide
    flange = Pos((5 + LOW[0]) / 2, (-25 + LOW[1]) / 2, 0) * Box(LOW[0] - 5, 25 + LOW[1], 25)
    flange = fillet(flange.edges().filter_by(Axis.X), 0.45)

    # link between the upper bosses: R59.4 above, 5 mm band with R30 on top
    j = meet(TOP, 35, END, 35, -1)
    u1, u2 = go(TOP, 55, 10), go(END, 60, 10)
    k = meet(u1, 59.4, u2, 59.4, -1)
    w1, w2 = on(TOP, 10, j), on(END, 10, j)
    link = slab(Face(Wire([
        seg(TOP, u1), arc(k, u1, u2), seg(u2, END),
        seg(END, w2), arc(j, w2, w1), seg(w1, TOP),
    ])), 25)
    link = link + disc(TOP, 10, 25) + disc(END, 10, 25)
    g1 = meet(TOP, 15, j, 35, 1)
    g2 = meet(END, 15, j, 35, -1)
    h1, h2 = go(TOP, 75, 10), go(END, 35, 10)
    m1, m2 = on(TOP, 10, g1), on(END, 10, g2)
    n1, n2 = on(j, 30, g1), on(j, 30, g2)
    pocket = Face(Wire([
        arc(TOP, h1, m1), arc(g1, m1, n1), arc(j, n1, n2), arc(g2, n2, m2),
        arc(END, m2, h2), seg(h2, (180, 60)), seg((180, 60), (h1[0], 60)),
        seg((h1[0], 60), h1),
    ]))
    step = Part() + extrude(Pos(0, 0, 10) * pocket, amount=10, dir=(0, 0, 1))
    link = link - step - mirror(step, Plane.XY)
    link = round_faces(link, 12.5, 0.5)

    ring = Cylinder(27.5, 40)
    ring = fillet(ring.edges().filter_by(GeomType.CIRCLE), 0.5)
    low = Cylinder(10, 29)
    low = Pos(LOW[0], LOW[1], 0) * fillet(low.edges().filter_by(GeomType.CIRCLE), 0.5)

    body = arm + flange + link + ring + low
    body = body - Cylinder(p["bore"] / 2, 60)
    for m in (TOP, LOW, END):
        body = body - disc(m, p["small_bore"] / 2, 60)
    # oil hole through the top of the large ring
    body = body - Pos(0, 25, 0) * Rot(90, 0, 0) * Cylinder(p["oil"] / 2, 20)
    return Pos(0, 0, 20) * body
