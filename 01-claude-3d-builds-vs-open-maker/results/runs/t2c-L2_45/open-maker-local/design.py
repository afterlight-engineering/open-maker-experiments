from build123d import *
import math

PARAMS = {
    "peak": {"value": 45, "min": 30, "max": 100, "step": 1, "label": "Peak diameter, outside"},
    "depth": {"value": 5, "min": 2, "max": 5, "step": 0.25, "label": "Wave depth, one side"},
    "wavelength": {"value": 10, "min": 10, "max": 14, "step": 0.5, "label": "Wavelength"},
    "cycles": {"value": 10, "min": 3, "max": 15, "step": 1, "label": "Number of waves"},
    "wall": {"value": 2, "min": 1.2, "max": 2, "step": 0.1, "label": "Wall"},
    "cuff": {"value": 5, "min": 3, "max": 20, "step": 1, "label": "Straight ends"},
}


def build(p):
    h = p["wall"] / 2
    amp = p["depth"] / 2
    wl = p["wavelength"]
    k = 2 * math.pi / wl
    n = int(round(p["cycles"]))
    cuff = p["cuff"]
    # The middle of the wall is a true sine; both faces lie half a wall
    # away from it, square to the surface, so the wall is even everywhere.
    mean = p["peak"] / 2 - h - amp
    low = mean - amp
    total = 2 * cuff + n * wl
    steepest = math.atan(amp * k)

    # Points along the wave, close together where the surface turns
    # on a wide bend and further apart in the tight inner bends.
    def quarter(parts):
        out = []
        for f in parts:
            s = min(1.0, math.tan(steepest * f) / (amp * k))
            out.append(math.asin(s) / k)
        return out

    wide = quarter([0, 0.2, 0.4, 0.6, 0.8])
    tight = quarter([0, 0.5, 0.8])

    def wave(side):
        at_low = tight if side > 0 else wide
        at_high = wide if side > 0 else tight
        ts = []
        for i in range(n):
            a = i * wl
            ts += [a + t for t in at_low]
            ts += [a + wl / 2 - t for t in reversed(at_high)]
            ts += [a + wl / 2 + t for t in at_high[1:]]
            ts += [a + wl - t for t in reversed(at_low[1:])]
        ts.append(n * wl)
        pts = []
        for t in ts:
            slope = amp * k * math.sin(k * t)
            size = math.sqrt(1 + slope * slope)
            r = mean - amp * math.cos(k * t) + side * h / size
            z = cuff + t - side * h * slope / size
            pts.append((r, z))
        return pts

    c = 0.4
    ro = low + h
    ri = low - h
    pts = [(ri, 0), (ro - c, 0), (ro, c)] + wave(1)
    pts += [(ro, total - c), (ro - c, total), (ri, total)] + wave(-1)[::-1]
    v = [Vector(r, 0, z) for r, z in pts]
    profile = Face(Wire.make_polygon(v, close=True))
    return Solid.revolve(profile, 360, Axis.Z)
