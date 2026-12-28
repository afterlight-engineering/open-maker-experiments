from build123d import *
import math

PARAMS = {
    "diameter": {"value": 20, "min": 14, "max": 40, "step": 0.5, "label": "Outside diameter"},
    "wall": {"value": 2, "min": 1.2, "max": 4, "step": 0.2, "label": "Wall"},
    "angle": {"value": 60, "min": 40, "max": 90, "step": 1, "label": "Angle between branches"},
    "stem": {"value": 35, "min": 15, "max": 90, "step": 1, "label": "Straight stem length"},
    "branch": {"value": 28, "min": 10, "max": 80, "step": 1, "label": "Straight branch length"},
    "crotch": {"value": 4, "min": 2, "max": 15, "step": 0.5, "label": "Fork rounding radius"},
}


def build(p):
    r = p["diameter"] / 2
    deg = p["angle"] / 2
    a = math.radians(deg)
    sa, ca = math.sin(a), math.cos(a)

    # Centre lines, shared by the outside and the bore
    rc = r + p["crotch"]                      # arc from branch to branch
    dt = rc / math.tan(a)                     # apex to where that arc begins
    rb = min(4 * r, 0.8 * dt / math.tan(a / 2))  # arc from stem to branch
    t = rb * math.tan(a / 2)
    z0 = p["stem"]
    za = z0 + t
    end = dt + p["branch"]
    zc = za + rc / sa

    def on_branch(d):
        return (d * sa, 0, za + d * ca)

    def flip(q):
        return (-q[0], q[1], q[2])

    def across(d):
        return Plane(origin=on_branch(d), x_dir=(ca, 0, -sa), z_dir=(sa, 0, ca))

    b, tp = on_branch(t), on_branch(dt)
    mid = (rb * (1 - math.cos(a / 2)), 0, z0 + rb * math.sin(a / 2))

    def body(rad, ext):
        half_out = Circle(rad) & (Pos(rad, 0) * Rectangle(2 * rad, 3 * rad))
        half_in = Circle(rad) & (Pos(-rad, 0) * Rectangle(2 * rad, 3 * rad))

        stem = Pos(0, 0, -ext) * Cylinder(
            rad, z0 + ext, align=(Align.CENTER, Align.CENTER, Align.MIN))
        bend = revolve(Pos(0, 0, z0) * half_out,
                       axis=Axis((rb, 0, z0), (0, 1, 0)), revolution_arc=deg)
        lower = extrude(across(t) * half_out, amount=dt - t, dir=(sa, 0, ca))
        tube = extrude(across(dt) * Circle(rad), amount=end - dt + ext, dir=(sa, 0, ca))
        saddle = revolve(across(dt) * half_in,
                         axis=Axis((0, 0, zc), (0, 1, 0)), revolution_arc=180 - 2 * deg)
        outline = [
            ThreePointArc((0, 0, z0), mid, b),
            Line(b, tp),
            ThreePointArc(tp, (0, 0, zc - rc), flip(tp)),
            Line(flip(tp), flip(b)),
            ThreePointArc(flip(b), flip(mid), (0, 0, z0)),
        ]
        core = extrude(make_face(outline), amount=rad, dir=(0, 1, 0), both=True)

        s = core + saddle
        for piece in (bend, lower, tube):
            s = s + piece + mirror(piece, about=Plane.YZ)
        return s + stem

    s = body(r, 0) - body(r - p["wall"], 1)

    # Break the sharp rims at the three openings
    rims = []
    for q in ((0, 0, 0), on_branch(end), flip(on_branch(end))):
        for f in s.faces().filter_by(GeomType.PLANE):
            if (f.center(CenterOf.MASS) - Vector(*q)).length < 0.1:
                rims += list(f.edges())
    if rims:
        s = chamfer(rims, 0.4)
    return s
