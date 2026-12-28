from build123d import *
import math

PARAMS = {
    "height": {"value": 150, "min": 100, "max": 220, "step": 1, "label": "Height"},
    "base_d": {"value": 60, "min": 50, "max": 90, "step": 1, "label": "Base diameter"},
    "mid_d": {"value": 70, "min": 60, "max": 90, "step": 1, "label": "Middle average diameter"},
    "top_d": {"value": 80, "min": 50, "max": 100, "step": 1, "label": "Top diameter"},
    "wave": {"value": 5, "min": 1, "max": 7, "step": 0.5, "label": "Wave amplitude"},
    "wall": {"value": 2.4, "min": 1.2, "max": 3, "step": 0.2, "label": "Wall"},
}

PEAKS = 6
POINTS = 72
FLOOR = 3.0


def build(p):
    h = p["height"]
    r0, rm, r1 = p["base_d"] / 2, p["mid_d"] / 2, p["top_d"] / 2

    def section(z, inset):
        t = z / h
        # Average radius: smooth curve through base, middle and top
        mean = (r0 * 2 * (t - 0.5) * (t - 1)
                + rm * 4 * t * (1 - t)
                + r1 * 2 * t * (t - 0.5))
        # Zero at both ends, full amplitude exactly halfway up
        amp = p["wave"] * math.sin(math.pi * t) ** 2
        pts = []
        for i in range(POINTS):
            a = 2 * math.pi * i / POINTS
            r = mean + amp * math.cos(PEAKS * a)
            dr = -amp * PEAKS * math.sin(PEAKS * a)
            # Outward normal of the curve, so the wall stays even
            nx = dr * math.sin(a) + r * math.cos(a)
            ny = -dr * math.cos(a) + r * math.sin(a)
            n = math.hypot(nx, ny)
            pts.append((r * math.cos(a) - inset * nx / n,
                        r * math.sin(a) - inset * ny / n, z))
        return Face(Wire([Edge.make_spline([Vector(*q) for q in pts], periodic=True)]))

    levels = 8
    outer = loft([section(h * i / levels, 0) for i in range(levels + 1)])
    top = h + 1
    inner = loft([section(FLOOR + (top - FLOOR) * i / levels, p["wall"])
                  for i in range(levels + 1)])
    return outer - inner
