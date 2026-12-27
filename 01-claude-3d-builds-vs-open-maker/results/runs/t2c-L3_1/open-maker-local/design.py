from build123d import *
import math

PARAMS = {
    "focal": {"value": 50, "min": 25, "max": 60, "step": 1, "label": "Focal length"},
    "depth": {"value": 100, "min": 70, "max": 130, "step": 1, "label": "Depth"},
    "wall": {"value": 3, "min": 2, "max": 6, "step": 0.2, "label": "Wall"},
}

# Vertex of the reflecting surface, in global coordinates
VX, VY = 100, 75


def build(p):
    f, d, w = p["focal"], p["depth"], p["wall"]
    rim = 2 * math.sqrt(f * d)

    # Back of the wall: the parabola moved outwards by the wall, at right angles
    def back(r):
        n = math.hypot(r, 2 * f)
        return (r * r / (4 * f) - w * 2 * f / n, r + w * r / n)

    # Radius at which the back meets the plane of the opening
    lo, hi = rim, rim + 4 * w
    for _ in range(50):
        mid = (lo + hi) / 2
        if back(mid)[0] < d:
            lo = mid
        else:
            hi = mid
    end = (lo + hi) / 2

    def at(x, r):
        return (VX + x, VY + r)

    # Below r = 2f the back would lean out too far, so a 45 degree cone carries it
    start = 2 * f
    sx, sr = back(start)
    foot = sr - (sx + w)
    n = 16
    pts = [at(*back(start + (end - start) * i / n)) for i in range(n + 1)]

    with BuildPart() as body:
        with BuildSketch(Plane.XY):
            with BuildLine():
                # A quadratic Bezier is exactly the parabola r^2 = 4 f x
                Bezier(at(0, 0), at(0, rim / 2), at(d, rim))
                Line(at(d, rim), pts[-1])
                Spline(*pts)
                Line(pts[0], at(-w, foot))
                Line(at(-w, foot), at(-w, 0))
                Line(at(-w, 0), at(0, 0))
            make_face()
        revolve(axis=Axis((VX, VY, 0), (1, 0, 0)))

    return {"Reflector": {"shape": body.part, "lies_on": "left"}}
