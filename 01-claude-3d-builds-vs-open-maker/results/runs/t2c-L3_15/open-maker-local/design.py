from build123d import *
import math

PARAMS = {
    "inner_d": {"value": 200, "min": 120, "max": 300, "step": 1, "label": "Inner diameter"},
    "straight": {"value": 25, "min": 5, "max": 60, "step": 1, "label": "Straight section"},
    "wall": {"value": 8, "min": 2, "max": 14, "step": 0.5, "label": "Wall"},
    "neck_od": {"value": 40, "min": 36, "max": 70, "step": 1, "label": "Neck outer diameter"},
    "neck_id": {"value": 30, "min": 8, "max": 32, "step": 1, "label": "Neck inner diameter"},
    "neck_h": {"value": 30, "min": 10, "max": 60, "step": 1, "label": "Neck height"},
}


def build(p):
    a = p["inner_d"] / 2      # half of the major axis
    b = a / 2                 # half of the minor axis, 2:1 head
    s = p["straight"]
    w = p["wall"]
    apex = s + b + w          # outer vertex

    # True offset of the ellipse: every point moved out by the wall
    # along its normal, so the wall is the same everywhere.
    n = 32
    pts = []
    for i in range(n + 1):
        t = math.pi / 2 * i / n
        nx, ny = b * math.cos(t), a * math.sin(t)
        k = w / math.hypot(nx, ny)
        pts.append((a * math.cos(t) + k * nx, s + b * math.sin(t) + k * ny))
    pts[0] = (a + w, s)
    pts[-1] = (0, apex)

    with BuildPart() as outer:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Line((0, 0), (a + w, 0))
                Line((a + w, 0), (a + w, s))
                Spline(*pts, tangents=[(0, 1), (-1, 0)])
                Line((0, apex), (0, 0))
            make_face()
        revolve(axis=Axis.Z)

    # Inside: an exact half ellipse on top of the straight section
    corner = (Align.MIN, Align.MIN)
    with BuildPart() as inner:
        with BuildSketch(Plane.XZ):
            with Locations((0, s)):
                Ellipse(a, b)
                Rectangle(a + 1, b + 1, align=corner, mode=Mode.INTERSECT)
            Rectangle(a, s, align=corner)
        revolve(axis=Axis.Z)

    up = (Align.CENTER, Align.CENTER, Align.MIN)
    top = apex + p["neck_h"]
    with BuildPart() as head:
        add(outer.part)
        with Locations((0, 0, s)):
            Cylinder(p["neck_od"] / 2, top - s, align=up)
        add(inner.part, mode=Mode.SUBTRACT)
        with Locations((0, 0, s)):
            Cylinder(p["neck_id"] / 2, top - s + 1, align=up, mode=Mode.SUBTRACT)
    return head.part
