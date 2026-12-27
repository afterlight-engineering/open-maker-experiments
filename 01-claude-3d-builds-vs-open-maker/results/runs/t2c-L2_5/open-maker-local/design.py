from build123d import *
import math

PARAMS = {
    "diameter": {"value": 20, "min": 12, "max": 40, "step": 0.5, "label": "Outer diameter"},
    "wall": {"value": 2.4, "min": 1.2, "max": 4, "step": 0.2, "label": "Wall"},
    "angle": {"value": 60, "min": 40, "max": 90, "step": 1, "label": "Angle between branches"},
    "crotch": {"value": 6, "min": 3, "max": 20, "step": 0.5, "label": "Rounding in the fork"},
    "main": {"value": 25, "min": 5, "max": 80, "step": 1, "label": "Main tube, straight part"},
    "branch": {"value": 25, "min": 5, "max": 80, "step": 1, "label": "Branches, straight part"},
}


def build(p):
    ro = p["diameter"] / 2
    ri = ro - p["wall"]
    h = math.radians(p["angle"] / 2)
    # distance from the centre to where every blend ends
    d = (ro + p["crotch"]) / math.tan(h)
    zc = p["main"] + d
    Y = Vector(0, 1, 0)
    C = Vector(0, 0, zc)
    a = Vector(math.sin(h), 0, math.cos(h))
    b = Vector(-math.sin(h), 0, math.cos(h))
    P0 = Vector(0, 0, p["main"])
    PA = C + a * d
    PB = C + b * d
    rm = d / math.tan(h / 2)
    OA = Vector(rm, 0, p["main"])
    OB = Vector(-rm, 0, p["main"])
    OT = Vector(0, 0, zc + d / math.cos(h))
    arcs = [(P0, PA, OA), (PA, PB, OT), (PB, P0, OB)]

    def turn(P, Q, O):
        u, v = P - O, Q - O
        return math.degrees(math.atan2(u.Z * v.X - u.X * v.Z, u.X * v.X + u.Z * v.Z))

    def body(r, extra):
        # flat heart between the three centre lines, tangent to all tubes
        edges = []
        for P, Q, O in arcs:
            m = O + ((P + Q) * 0.5 - O).normalized() * (P - O).length
            edges.append(Edge.make_three_point_arc(P, m, Q))
        s = extrude(Face(Wire(edges)), amount=r, dir=(0, 1, 0), both=True)
        # a half round along each of the three blends
        for P, Q, O in arcs:
            t = turn(P, Q, O)
            if t < 0:
                P, Q, t = Q, P, -t
            u = (O - P).normalized()
            half = Face(Wire([
                Edge.make_three_point_arc(P + Y * r, P + u * r, P - Y * r),
                Edge.make_line(P - Y * r, P + Y * r),
            ]))
            s = s + revolve(half, axis=Axis(O, (0, 1, 0)), revolution_arc=t)
        # the three straight tubes
        low = (Align.CENTER, Align.CENTER, Align.MIN)
        for P, way, n in [(P0, Vector(0, 0, -1), p["main"]), (PA, a, p["branch"]), (PB, b, p["branch"])]:
            s = s + Plane(origin=P, x_dir=(0, 1, 0), z_dir=way) * Cylinder(r, n + extra, align=low)
        return s

    pipe = body(ro, 0) - body(ri, 1)

    ends = [Vector(0, 0, 0), PA + a * p["branch"], PB + b * p["branch"]]
    rims = [e for e in pipe.edges().filter_by(GeomType.CIRCLE)
            if min((e.arc_center - q).length for q in ends) < 0.01]
    return chamfer(rims, 0.4)
