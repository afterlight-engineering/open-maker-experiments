from build123d import *
import math

PARAMS = {
    "length": {"value": 120, "min": 80, "max": 200, "step": 1, "label": "Length"},
    "width": {"value": 78, "min": 55, "max": 130, "step": 1, "label": "Width"},
    "rise": {"value": 48, "min": 25, "max": 60, "step": 1, "label": "Arch height"},
    "wall": {"value": 3, "min": 1.6, "max": 4, "step": 0.2, "label": "Wall"},
    "hole": {"value": 31, "min": 15, "max": 36, "step": 1, "label": "Round opening"},
}

# Half outline of the large opening, seen square to the wall:
# (share of half width, share of half length along the slope)
OUTLINE = [(0, 0.22), (0.27, 0.205), (0.54, 0.135), (0.685, 0.0),
           (0.67, -0.15), (0.56, -0.275), (0.34, -0.34), (0, -0.36)]


def build(p):
    a, b, h = p["length"] / 2, p["width"] / 2, p["rise"]
    tilt = 0.03 * p["length"]  # one end sits a little higher than the other

    # A saddle z = h * (u^2 - v^2) + tilt * u, exact as a 3 x 3 Bezier surface
    c = [1, -1, 1]
    pts = [[Vector((i - 1) * a, (j - 1) * b, h * (c[i] - c[j]) + tilt * (i - 1))
            for j in range(3)] for i in range(3)]
    face = Face.make_bezier_surface(pts)

    # Large opening: cut square to the wall at its middle
    u = -0.64
    slope = (2 * h * u + tilt) / a
    n = math.hypot(1, slope)
    along = Vector(-1 / n, 0, -slope / n)
    normal = Vector(-slope / n, 0, 1 / n)
    mid = Vector(u * a, 0, h * u * u + tilt * u)
    below = 2 * (a + h)
    start = mid - normal * below
    half = [(y * b, s * a) for y, s in OUTLINE]
    ring = half + [(-y, s) for y, s in reversed(half[1:-1])]
    big = Face(Wire([Edge.make_spline(
        [start + Vector(0, y, 0) + along * s for y, s in ring], periodic=True)]))
    big = Solid.extrude(big, normal * (below + a))

    small = Pos(0.585 * a, 0, 0) * Cylinder(p["hole"] / 2, 8 * h)

    sheet = face.cut(big).cut(small)
    skin = sheet.faces()[0]
    solid = thicken(skin, amount=p["wall"] / 2, both=True).solids()[0]
    return Pos(0, 0, -solid.bounding_box().min.Z) * solid
