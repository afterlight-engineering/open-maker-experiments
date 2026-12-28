from build123d import *
import math

PARAMS = {
    "inner_d": {"value": 200, "min": 120, "max": 230, "step": 1, "label": "Inner diameter"},
    "straight": {"value": 25, "min": 5, "max": 60, "step": 1, "label": "Straight section"},
    "wall": {"value": 8, "min": 3, "max": 12, "step": 0.5, "label": "Wall"},
    "nozzle_od": {"value": 40, "min": 36, "max": 60, "step": 1, "label": "Nozzle outer diameter"},
    "nozzle_id": {"value": 30, "min": 10, "max": 32, "step": 1, "label": "Nozzle inner diameter"},
    "nozzle_h": {"value": 30, "min": 10, "max": 60, "step": 1, "label": "Nozzle height"},
}


def dome(a, b, h, t, bottom):
    # Revolved half ellipse, moved outward by t at right angles to its surface
    n = 32
    pts = []
    for i in range(n + 1):
        u = math.pi / 2 * i / n
        c, s = math.cos(u), math.sin(u)
        length = math.hypot(b * c, a * s)
        pts.append((a * c + t * b * c / length, h + b * s + t * a * s / length))
    pts[0] = (a + t, h)
    pts[-1] = (0, h + b + t)
    with BuildPart() as body:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline((0, h + b + t), (0, bottom), (a + t, bottom), (a + t, h))
                Spline(*pts, tangents=[(0, 1), (-1, 0)])
            make_face()
        revolve(axis=Axis.Z)
    return body.part


def build(p):
    a = p["inner_d"] / 2
    b = a / 2                      # 2:1 ellipse
    h = p["straight"]
    t = p["wall"]
    top = h + b + t + p["nozzle_h"]  # measured from the outer vertex
    start = h + b / 2
    up = (Align.CENTER, Align.CENTER, Align.MIN)

    outer = dome(a, b, h, t, 0)
    inner = dome(a, b, h, 0, -1)
    nozzle = Pos(0, 0, start) * Cylinder(p["nozzle_od"] / 2, top - start, align=up)
    bore = Pos(0, 0, start) * Cylinder(p["nozzle_id"] / 2, top - start + 1, align=up)
    return outer + nozzle - inner - bore
