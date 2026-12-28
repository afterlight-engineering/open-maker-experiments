from build123d import *
import math

PARAMS = {
    "peak": {"value": 45, "min": 41, "max": 52, "step": 0.5, "label": "Peak diameter, outside"},
    "trough": {"value": 35, "min": 28, "max": 39, "step": 0.5, "label": "Trough diameter, outside"},
    "wall": {"value": 2.0, "min": 1.2, "max": 2.4, "step": 0.1, "label": "Wall"},
    "pitch": {"value": 10, "min": 8, "max": 16, "step": 0.5, "label": "Wavelength"},
    "waves": {"value": 10, "min": 3, "max": 16, "step": 1, "label": "Number of waves"},
    "end": {"value": 5, "min": 3, "max": 25, "step": 1, "label": "Straight end, each"},
}


def build(p):
    h = p["wall"] / 2
    pitch = p["pitch"]
    n = int(round(p["waves"]))
    end = p["end"]
    z1 = end + n * pitch
    total = z1 + end
    # The sine runs along the middle of the wall
    mean = (p["peak"] + p["trough"]) / 4 - h
    amp = (p["peak"] - p["trough"]) / 4

    def middle(z):
        if z <= end or z >= z1:
            return mean - amp
        return mean - amp * math.cos(2 * math.pi * (z - end) / pitch)

    # True offset of the middle line by half a wall: side +1 outside, -1 inside
    def surface(z, side):
        def reach(a):
            return side * middle(z + h * math.sin(a)) + h * math.cos(a)

        steps = 60
        width = math.pi / steps
        best = max((-math.pi / 2 + i * width for i in range(steps + 1)), key=reach)
        lo, hi = best - width, best + width
        for _ in range(35):
            a = lo + (hi - lo) / 3
            b = hi - (hi - lo) / 3
            if reach(a) < reach(b):
                lo = a
            else:
                hi = b
        return side * reach((lo + hi) / 2)

    def curve(za, zb, side):
        count = max(8, int(round(28 * (zb - za) / pitch)))
        zs = [za + (zb - za) * i / count for i in range(count + 1)]
        return [(surface(z, side), z) for z in zs]

    ro = p["trough"] / 2
    ri = ro - p["wall"]
    c = 0.4

    # Outside is split at the troughs, inside at the crests
    outer = [end + i * pitch for i in range(n + 1)]
    inner = [end] + [end + (i + 0.5) * pitch for i in range(n)] + [z1]

    with BuildPart() as hose:
        with BuildSketch(Plane.XZ):
            with BuildLine():
                Polyline((ri, 0), (ro - c, 0), (ro, c), (surface(end, 1), end))
                for a, b in zip(outer[:-1], outer[1:]):
                    Spline(*curve(a, b, 1))
                Polyline((surface(z1, 1), z1), (ro, total - c), (ro - c, total), (ri, total), (surface(z1, -1), z1))
                for a, b in zip(inner[:-1], inner[1:]):
                    Spline(*curve(a, b, -1))
                Line((surface(end, -1), end), (ri, 0))
            make_face()
        revolve(axis=Axis.Z)
    return hose.part
