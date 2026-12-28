from build123d import *
import math

PARAMS = {
    "tap": {"value": 2.0, "min": 1.6, "max": 2.4, "step": 0.1, "label": "M2 hole diameter"},
    "pocket": {"value": 1.8, "min": 1.0, "max": 2.2, "step": 0.1, "label": "Pocket depth per side"},
    "bore": {"value": 3.0, "min": 2.0, "max": 3.4, "step": 0.1, "label": "Pin hole diameter"},
    "bore_depth": {"value": 7.8, "min": 3.0, "max": 8.5, "step": 0.1, "label": "Pin hole depth"},
}

SLOPE = math.tan(math.radians(2.1))
BX = 22.5      # screw boss axis
PX = 8.5       # pin axis
T = 3.0        # half plate thickness


def edge_y(x):
    return 14.5 + (27.5 - x) * SLOPE


def good(s):
    return s.is_valid and len(s.solids()) == 1


def rounded(points):
    """Closed face from (x, y, radius) corners, exact tangent arcs."""
    n = len(points)
    arcs = []
    for i in range(n):
        x, y, r = points[i]
        c = Vector(x, y)
        a = (Vector(points[i - 1][0], points[i - 1][1]) - c).normalized()
        b = (Vector(points[(i + 1) % n][0], points[(i + 1) % n][1]) - c).normalized()
        if r == 0:
            arcs.append((c, None, c))
            continue
        half = math.acos(max(-1, min(1, a.dot(b)))) / 2
        t = r / math.tan(half)
        bis = (a + b).normalized()
        mid = c + bis * (r / math.sin(half) - r)
        arcs.append((c + a * t, mid, c + b * t))
    edges = []
    for i in range(n):
        s, m, e = arcs[i]
        if m is not None:
            edges.append(ThreePointArc(s, m, e))
        nxt = arcs[(i + 1) % n][0]
        if (nxt - e).length > 1e-4:
            edges.append(Line(e, nxt))
    return make_face(Wire(edges))


def y_cyl(x, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, 0) * Rot(-90, 0, 0) * Cylinder(r, y1 - y0)


def y_cone(x, r0, r1, y0, y1):
    return Pos(x, (y0 + y1) / 2, 0) * Rot(-90, 0, 0) * Cone(r0, r1, y1 - y0)


def build(p):
    # plate and end bosses, seen along Y
    with BuildSketch() as prof:
        Rectangle(2 * BX, 2 * T)
        with Locations((-BX, 0), (BX, 0)):
            Circle(5)
        corners = [v for v in prof.vertices()
                   if abs(abs(v.X) - (BX - 4)) < 0.01 and abs(abs(v.Y) - T) < 0.01]
        fillet(corners, 0.5)
    bar = extrude(Plane.XZ * prof.sketch, 20, both=True)

    # front outline: tapered top and bottom, open sides
    far = 30
    outline = rounded([
        (-far, -edge_y(-far), 0), (far, -edge_y(far), 0),
        (far, -8.5, 0), (15.5, -8.5, 3), (15.5, 8.5, 3), (far, 8.5, 0),
        (far, edge_y(far), 0), (-far, edge_y(-far), 0),
        (-far, 8.5, 0), (-15.5, 8.5, 3), (-15.5, -8.5, 3), (-far, -8.5, 0),
    ])
    body = bar & extrude(outline, 10, both=True)
    outer = [e for e in body.edges()
             if abs((e @ 0.5).Y) > 14 and abs((e % 0.5).Y) < 0.9]
    body = fillet(outer, 0.5)

    # the open sides are rounded on a plain slab, up to where the bosses begin
    slab = Box(40, 24, 2 * T)
    for s in (-1, 1):
        a, b = 15.5 * s, 30 * s
        pts = [(a, -8.5, 3), (b, -8.5, 0), (b, 8.5, 0), (a, 8.5, 3)]
        slab = slab - extrude(rounded(pts), 10, both=True)
    side = [e for e in slab.edges()
            if abs((e @ 0.5).Y) < 8.6 and abs((e % 0.5).Z) < 0.5
            and abs((e @ 0.5).X) < 19.9]
    crumbs = (slab - fillet(side, 0.5)) & Box(36.5, 30, 10)
    eased = body - crumbs
    if good(eased):
        body = eased

    # pin, turned about its own axis; its top end hides inside the blend block
    k = 0.5 * math.sqrt(0.5)
    turned = Wire([
        Line((0, -23), (2.5, -23)),
        ThreePointArc((2.5, -23), (2.5 + k, -22.5 - k), (3, -22.5)),
        Line((3, -22.5), (3, -19.5)),
        ThreePointArc((3, -19.5), (3.5 - k, -19.5 + k), (3.5, -19)),
        Line((3.5, -19), (4, -19)),
        ThreePointArc((4, -19), (4 + k, -18.5 - k), (4.5, -18.5)),
        Line((4.5, -18.5), (4.5, -14.2)),
        Line((4.5, -14.2), (0, -14.2)),
        Line((0, -14.2), (0, -23)),
    ])
    pin = Pos(PX, 0, 0) * revolve(make_face(turned), Axis.Y, 360)

    # R3 blends between pin boss and plate faces
    q = 3 / math.sqrt(0.36 + 3.24)
    mx, mz = 4.5 - 0.6 * q, 6 - 1.8 * q
    web = make_face(Wire([
        ThreePointArc((-2.7, 3.6), (0, 4.5), (2.7, 3.6)),
        ThreePointArc((2.7, 3.6), (mx, mz), (4.5, 3)),
        Line((4.5, 3), (4.5, -3)),
        ThreePointArc((4.5, -3), (mx, -mz), (2.7, -3.6)),
        ThreePointArc((2.7, -3.6), (0, -4.5), (-2.7, -3.6)),
        ThreePointArc((-2.7, -3.6), (-mx, -mz), (-4.5, -3)),
        Line((-4.5, -3), (-4.5, 3)),
        ThreePointArc((-4.5, 3), (-mx, mz), (-2.7, 3.6)),
    ]))
    web = Plane(origin=(PX, -13.2, 0), x_dir=(1, 0, 0), z_dir=(0, -1, 0)) * extrude(web, 5)
    soft = fillet(web.edges().group_by(Axis.Y)[-1], 0.5)
    under = extrude(make_face(Polyline(
        (-far, -edge_y(-far)), (far, -edge_y(far)), (far, 0), (-far, 0), close=True)), 10, both=True)
    joined = body + (soft & under) + pin
    if not good(joined):
        joined = body + (web & under) + pin
    if not good(joined):
        joined = body + y_cyl(PX, 4.5, -15, -13.2) + pin
    body = joined

    # pockets, both faces, mirrored about the middle rib
    face = rounded([
        (-13.5, 1, 1.5), (13.5, 1, 1.5), (13.5, 10.5, 1.5), (16.5, 10.5, 1.2),
        (16.5, 12.9, 1.2), (-16.5, 14.1, 1.5), (-16.5, 10.5, 1.5), (-13.5, 10.5, 1.5),
    ])
    tool = Pos(0, 0, T - p["pocket"]) * extrude(face, 5)
    round_tool = fillet(tool.edges().group_by(Axis.Z)[0], 0.5)
    if good(round_tool):
        tool = round_tool
    low = mirror(tool, Plane.XZ)
    for t in (tool, low):
        body = body - t
        body = body - mirror(t, Plane.XY)

    # M2 holes through all four bosses, 0.5 chamfer at each mouth
    r = p["tap"] / 2
    for x in (-BX, BX):
        f = edge_y(x)
        body = body - y_cyl(x, r, -20, 20)
        body = body - y_cone(x, r, r + 1, f - 0.5, f + 0.5)
        body = body - y_cone(x, r + 1, r, -f - 0.5, -f + 0.5)
        body = body - y_cone(x, r + 1, r, 8, 9)
        body = body - y_cone(x, r, r + 1, -9, -8)

    # blind hole in the pin
    b = p["bore"] / 2
    body = body - y_cyl(PX, b, -24, -23 + p["bore_depth"])
    body = body - y_cone(PX, b + 1, b, -23.5, -22.5)

    return Pos(0, 0, 5) * body
