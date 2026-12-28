from build123d import *
import math

PARAMS = {
    "depth": {"value": 100, "min": 95, "max": 130, "step": 1, "label": "Housing depth"},
    "port_top": {"value": 118.5, "min": 110, "max": 150, "step": 0.5, "label": "Port top from centre"},
    "centre_bore": {"value": 50, "min": 30, "max": 58, "step": 0.5, "label": "Centre bore"},
    "window": {"value": 27.5, "min": 15, "max": 29, "step": 0.5, "label": "Web holes"},
    "bolt": {"value": 10, "min": 4, "max": 10, "step": 0.5, "label": "Flange bolt holes"},
    "port_bolt": {"value": 7, "min": 3, "max": 8, "step": 0.5, "label": "Port bolt holes"},
}

R_BORE = 85.0
R_BODY = 96.0
FLAT = 106.3 * math.cos(math.radians(15))
BOTTOM = 100.0


def pol(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def arc_mid(c, p, q):
    r = math.hypot(p[0] - c[0], p[1] - c[1])
    vx = p[0] + q[0] - 2 * c[0]
    vy = p[1] + q[1] - 2 * c[1]
    n = math.hypot(vx, vy)
    return (c[0] + r * vx / n, c[1] + r * vy / n)


def face_of(segs):
    edges = []
    for s in segs:
        pts = [Vector(*q) for q in s]
        if len(pts) == 2:
            edges.append(Edge.make_line(pts[0], pts[1]))
        else:
            edges.append(Edge.make_three_point_arc(pts[0], pts[1], pts[2]))
    return Face(Wire(edges))


def arc(c, p, q):
    return (p, arc_mid(c, p, q), q)


def body_face():
    k = math.sqrt(0.5)
    rc = 107.6 - 7
    dn = FLAT - 7
    t = math.sqrt(rc * rc - dn * dn)
    c = (k * (dn + t), k * (dn - t))
    ac = math.degrees(math.atan2(c[1], c[0]))
    rf = R_BODY + 7
    da = math.degrees(math.acos((rc * rc + rf * rf - 196) / (2 * rc * rf)))
    af = ac - da
    f = pol(rf, af)
    a = pol(R_BODY, af)
    b = ((c[0] + f[0]) / 2, (c[1] + f[1]) / 2)
    e = (c[0] + 7 * k, c[1] + 7 * k)

    def sw(q):
        return (q[1], q[0])

    def dnw(q):
        return (q[0], -q[1])

    g = (dn / k - (BOTTOM - 7), -(BOTTOM - 7))
    g1 = (g[0], -BOTTOM)
    g2 = (g[0] + 7 * k, g[1] - 7 * k)
    right = [
        arc(g, g1, g2),
        (g2, dnw(e)),
        arc(dnw(c), dnw(e), dnw(b)),
        arc(dnw(f), dnw(b), dnw(a)),
        arc((0, 0), dnw(a), a),
        arc(f, a, b),
        arc(c, b, e),
        (e, sw(e)),
        arc(sw(c), sw(e), sw(b)),
        arc(sw(f), sw(b), sw(a)),
    ]
    left = []
    for s in reversed(right):
        left.append(tuple((-q[0], q[1]) for q in reversed(s)))
    top = sw(a)
    tl = (-top[0], top[1])
    return face_of(right + [arc((0, 0), top, tl)] + left + [((-g1[0], g1[1]), g1)])


def port_face():
    da = math.degrees(math.acos((37.5 ** 2 + 47.5 ** 2 - 17.5 ** 2) / (2 * 37.5 * 47.5)))
    segs = []
    for i in range(6):
        a = 60 * i
        l = pol(37.5, a)
        g1 = pol(47.5, a - da)
        g2 = pol(47.5, a + da)
        w = 7.5 / 17.5
        p1 = pol(37.5, a - da)
        q1 = (l[0] + (g1[0] - l[0]) * w, l[1] + (g1[1] - l[1]) * w)
        q2 = (l[0] + (g2[0] - l[0]) * w, l[1] + (g2[1] - l[1]) * w)
        p2 = pol(37.5, a + da)
        segs.append(arc(g1, p1, q1))
        segs.append((q1, pol(45, a), q2))
        segs.append(arc(g2, q2, p2))
        segs.append(arc((0, 0), p2, pol(37.5, a + 60 - da)))
    return face_of(segs)


def tab_section(theta):
    """Half profile of a side tab: R5 outside, R3 into the body."""
    ct = math.cos(math.radians(theta))
    top = R_BORE + 16.1
    pc = (11.0, top - 5)

    def base(s):
        x = math.sqrt(R_BODY ** 2 - (s * ct) ** 2)
        return x, -s * ct * ct / x

    lo, hi = -20.0, 80.0
    for i in range(50):
        m = (lo + hi) / 2
        q = (11 + 8 * math.cos(math.radians(m)), pc[1] + 8 * math.sin(math.radians(m)))
        x, sl = base(q[0])
        if (q[1] - x) / math.sqrt(1 + sl * sl) > 2.96:
            hi = m
        else:
            lo = m
    x, sl = base(q[0])
    n = math.sqrt(1 + sl * sl)
    e = (q[0] + 3 * sl / n, q[1] - 3 / n)
    j = (pc[0] + (q[0] - pc[0]) * 5 / 8, pc[1] + (q[1] - pc[1]) * 5 / 8)
    a = (11.0, top)
    return top, [arc(pc, a, j), arc(q, j, e), (e, (e[0], 91.0))]


def tab():
    zc = 34.0
    wires = []
    for i in range(13):
        th = 15.0 * i
        c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
        top, segs = tab_section(th)
        allsegs = [((4.0, 91.0), (4.0, top)), ((4.0, top), (11.0, top))] + segs
        allsegs.append(((segs[-1][1][0], 91.0), (4.0, 91.0)))
        edges = []
        for g in allsegs:
            pts = [Vector(q[1], q[0] * c, zc + q[0] * s) for q in g]
            if len(pts) == 2:
                edges.append(Edge.make_line(pts[0], pts[1]))
            else:
                edges.append(Edge.make_three_point_arc(pts[0], pts[1], pts[2]))
        wires.append(Wire(edges))
    round_end = Solid.make_loft(wires)
    top, segs = tab_section(0)
    half = [tuple((q[1], q[0], zc) for q in g) for g in segs]
    other = [tuple((q[0], -q[1], q[2]) for q in reversed(g)) for g in reversed(half)]
    se = segs[-1][1][0]
    full = other + [((top, -11.0, zc), (top, 11.0, zc))] + half + [((91.0, se, zc), (91.0, -se, zc))]
    straight = extrude(face_of(full), amount=zc, dir=(0, 0, -1))
    return straight + round_end


def pocket(half_angle, centre):
    """Room between two ribs, above the web; z = 0 is the middle of the web.
    It ends just outside the foot of the sloping ribs."""
    ro = 81.7

    def pt(r, sgn):
        return pol(r, sgn * (half_angle - math.degrees(math.asin(2.5 / r))))
    f = face_of([
        (pt(35, -1), pt(ro, -1)),
        (pt(ro, -1), (ro, 0), pt(ro, 1)),
        (pt(ro, 1), pt(35, 1)),
        (pt(35, 1), (35, 0), pt(35, -1)),
    ])
    s = extrude(f, amount=18, dir=(0, 0, 1))
    es = []
    for e in s.edges():
        m = e.position_at(0.5)
        if math.hypot(m.X, m.Y) < 70 and m.Z < 17:
            es.append(e)
    s = fillet(es, 2.5)
    return Rot(0, 0, centre) * Pos(0, 0, 4) * s


def build(p):
    depth = p["depth"]
    z0 = depth / 2
    up = Pos(0, 0, z0) * Rot(-90, 0, 0)   # local z becomes +Y of the housing

    # outside
    body = extrude(body_face(), amount=depth, dir=(0, 0, 1))
    t = tab()
    body = body + t + mirror(t, about=Plane.YZ)
    port = up * Pos(0, 0, 76) * extrude(port_face(), amount=p["port_top"] - 76, dir=(0, 0, 1))
    joined = body + port
    seam = new_edges(body, port, combined=joined)
    body = fillet(seam, 1.5)

    # both sides of the bore, down to the hub, the sloping ribs and the web
    tn = math.tan(math.radians(22.5))
    rw = 42.15 + 16 / tn
    h = z0 + 1
    prof = face_of([
        ((0, 0, 20), (42.15, 0, 20)),
        ((42.15, 0, 20), (rw, 0, 4)),
        ((rw, 0, 4), (82.5, 0, 4)),
        ((82.5, 0, 4), (82.5 + 2.5 * math.sqrt(0.5), 0, 6.5 - 2.5 * math.sqrt(0.5)), (85, 0, 6.5)),
        ((85, 0, 6.5), (85, 0, h)),
        ((85, 0, h), (0, 0, h)),
        ((0, 0, h), (0, 0, 20)),
    ])
    cav = revolve(prof, axis=Axis.Z)
    tools = [cav] + [pocket(18, a) for a in (18, -18, -54, -90, -126, -162, 162)] + [pocket(54, 90)]
    for tool in tools:
        body = body - Pos(0, 0, z0) * tool
        body = body - Pos(0, 0, z0) * mirror(tool, about=Plane.XY)

    # upright boss between hub and port
    xf = math.sqrt(20 ** 2 - 6.5 ** 2)
    sk = Rectangle(2 * xf, 13)
    for sx in (-1, 1):
        for sy in (-1, 1):
            sk = sk - Pos(sx * xf, sy * 6.5) * Circle(2.5)
    sk = sk + Circle(17.5)
    body = body + up * Pos(0, 0, 25) * extrude(sk, amount=31.3)

    # opening in the web under the port
    w = face_of([
        ((-39.7, 56.3), (39.7, 56.3)),
        ((39.7, 56.3), (65, 56.3 + 25.3 * tn)),
        ((65, 56.3 + 25.3 * tn), (65, 90)),
        ((65, 90), (-65, 90)),
        ((-65, 90), (-65, 56.3 + 25.3 * tn)),
        ((-65, 56.3 + 25.3 * tn), (-39.7, 56.3)),
    ])
    opening = extrude(w, amount=depth, dir=(0, 0, 1))
    low = (Align.CENTER, Align.CENTER, Align.MIN)
    opening = opening & Cylinder(R_BORE, depth, align=low)
    body = body - opening

    # hub
    body = body - Cylinder(p["centre_bore"] / 2, depth, align=low)
    body = body - Pos(0, 0, z0 + 4) * Cylinder(30, 17, align=low)
    body = body - Pos(0, 0, z0 - 21) * Cylinder(30, 17, align=low)
    well = up * Pos(0, 0, 25) * Cylinder(13.5, 40, align=low)
    body = body - (well - Cylinder(35, depth, align=low))

    # port
    body = body - up * Pos(0, 0, 70) * Cylinder(32.5, p["port_top"], align=low)
    for i in range(6):
        x, y = pol(37.5, 60 * i)
        body = body - up * Pos(x, y, 66) * Cylinder(p["port_bolt"] / 2, p["port_top"], align=low)

    # holes along the axis
    for a in (30, 60, 120, 150, 210, 240, 300, 330):
        x, y = pol(97.5, a)
        body = body - Pos(x, y, 0) * Cylinder(p["bolt"] / 2, depth, align=low)
    for a in (18, -18, -54, -90, -126, -162, 162):
        x, y = pol(65, a)
        body = body - Pos(x, y, 0) * Cylinder(p["window"] / 2, depth, align=low)

    # side tabs: hole 11 deep from the tab face (101.1), 34 from the back
    for s in (-1, 1):
        body = body - Pos(s * (R_BORE + 5.1 + 6), 0, 34) * Rot(0, 90, 0) * Cylinder(5, 12)

    # slots and four holes on the slanting sides, turned by 90 degrees each
    k = math.sqrt(0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            def at(u, z, d):
                return Plane(origin=((sx * d + sy * u) * k, (sy * d - sx * u) * k, z0 + z),
                             x_dir=(0, 0, 1), z_dir=(sx, sy, 0))
            body = body - at(2.5, 0, FLAT - 10) * extrude(SlotCenterToCenter(20, 25), amount=15)
            for u in (-10, 15):
                for z in (-30, 30):
                    body = body - at(u, z, 81) * Cylinder(5, 30, align=low)
    return body
